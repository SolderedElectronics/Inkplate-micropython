"""Get the weather from Open-Meteo and the time from the internet, for the OpenMeteo weather station.

The MicroPython version of NetworkFunctions.cpp in the Arduino example.
"""

import time
import requests

DAY_NAMES = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]  # time.localtime() counts from Monday


# Turn the weather code from Open-Meteo into words
def weather_description(code):
    if code == 0:
        return "Clear sky"
    if code in (1, 2, 3):
        return "Mainly clear, partly cloudy"
    if code in (45, 48):
        return "Fog"
    if code in (51, 53, 55):
        return "Drizzle"
    if code in (56, 57):
        return "Freezing Drizzle"
    if code in (61, 63, 65):
        return "Rain"
    if code in (66, 67):
        return "Freezing Rain"
    if code in (71, 73, 75):
        return "Snowfall"
    if code == 77:
        return "Snow grains"
    if code in (80, 81, 82):
        return "Rain showers"
    if code in (85, 86):
        return "Snow showers"
    if code == 95:
        return "Thunderstorm"
    if code in (96, 99):
        return "Thunderstorm, hail"
    return "Unknown condition"


# "2025-04-08T06:11" becomes "06:11"
def extract_time(date_time):
    index = date_time.find("T")
    if index != -1:
        return date_time[index + 1 : index + 6]
    return "??:??"


# Ask Open-Meteo for the weather and return everything the screen shows, or None if it fails
def fetch_weather_data(latitude, longitude, use_metric, time_zone):
    url = (
        "https://api.open-meteo.com/v1/forecast?latitude={:.4f}&longitude={:.4f}"
        "&daily=temperature_2m_max,temperature_2m_min,sunrise,sunset,wind_speed_10m_max,"
        "wind_direction_10m_dominant,precipitation_probability_max,weather_code,uv_index_max"
        "&hourly=temperature_2m,precipitation_probability"
        "&current=temperature_2m,precipitation,wind_speed_10m,weather_code,apparent_temperature,"
        "relative_humidity_2m,is_day"
        "&timezone=auto"
    ).format(latitude, longitude)
    if not use_metric:
        url += "&temperature_unit=fahrenheit&wind_speed_unit=mph&precipitation_unit=inch"

    try:
        response = requests.get(url)
        doc = response.json()
        response.close()
    except (OSError, ValueError):
        return None

    # The local time, from the clock set by ntptime and the time zone in main.py
    now = time.localtime(time.time() + time_zone * 3600)
    current_hour = now[3]

    data = {}
    data["temperature_label"] = " C" if use_metric else " F"
    data["speed_label"] = " km/h" if use_metric else " mph"
    data["last_updated_date"] = "{:04d}-{:02d}-{:02d}".format(now[0], now[1], now[2])
    data["last_updated_time"] = "{:02d}:{:02d}".format(now[3], now[4])

    current = doc["current"]
    daily = doc["daily"]
    hourly = doc["hourly"]

    data["current_temp"] = current["temperature_2m"]
    data["feels_like"] = current["apparent_temperature"]
    data["sunrise"] = extract_time(daily["sunrise"][0])
    data["sunset"] = extract_time(daily["sunset"][0])
    data["uv_index"] = daily["uv_index_max"][0]
    data["precipitation"] = current["precipitation"]
    data["wind_speed"] = current["wind_speed_10m"]
    data["is_day"] = bool(current["is_day"])
    data["weather_code"] = current["weather_code"]
    data["weather_description"] = weather_description(current["weather_code"])

    # Seven days, starting today
    data["daily_min"] = daily["temperature_2m_min"][:7]
    data["daily_max"] = daily["temperature_2m_max"][:7]
    data["daily_codes"] = daily["weather_code"][:7]
    data["daily_names"] = [DAY_NAMES[(now[6] + i) % 7] for i in range(7)]

    # Six hours, starting with the current one. The hourly list starts at midnight today.
    data["hourly_temps"] = hourly["temperature_2m"][current_hour : current_hour + 6]
    data["hourly_precip"] = hourly["precipitation_probability"][current_hour : current_hour + 6]
    data["hourly_times"] = [
        extract_time(t) for t in hourly["time"][current_hour : current_hour + 6]
    ]
    return data
