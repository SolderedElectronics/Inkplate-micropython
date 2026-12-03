"""Show the current weather and the battery voltage on the Inkplate 13,
then sleep for 30 minutes and update it again.

Connection: none, the screen is on the board. Power over USB-C or a Li-ion battery. Needs Wi-Fi.
Board:      Soldered Inkplate 13, running the Inkplate MicroPython firmware
Library:    inkplate13spectra, installed with mpremote mip
Save it on the board as main.py, so it runs again after every wake-up.

Author: Borna Zelenika @ soldered.com
"""

import time
import machine
import network
import requests
from inkplate13_spectra import Inkplate

# Your Wi-Fi name and password
ssid = ""
password = ""

# The city to show the weather for
CITY = "Osijek"

# Milliseconds between two updates: 30 minutes
SLEEP_MS = 30 * 60 * 1000

# RTC memory keeps its content through deep sleep. It counts the updates.
rtc = machine.RTC()
saved = rtc.memory()
updates = int(saved.decode()) + 1 if saved else 1
rtc.memory(str(updates).encode())

inkplate = Inkplate()
station = network.WLAN(network.STA_IF)


# Turn the weather code from Open-Meteo into words
def describe(code):
    if code == 0:
        return "Clear sky"
    if code <= 3:
        return "Partly cloudy"
    if code <= 48:
        return "Fog"
    if code <= 57:
        return "Drizzle"
    if code <= 67:
        return "Rain"
    if code <= 77:
        return "Snow"
    if code <= 82:
        return "Rain showers"
    if code <= 86:
        return "Snow showers"
    return "Thunderstorm"


# Turn off the Wi-Fi and sleep until the next update. The script ends here.
def go_to_sleep():
    station.disconnect()
    station.active(False)
    # A window to catch the board awake, so you can upload a new script
    time.sleep(10)
    machine.deepsleep(SLEEP_MS)


# Show a message, then sleep and try again at the next update
def fail(message):
    inkplate.clear_display()
    inkplate.set_text_size(3)
    inkplate.print_text(80, 200, message)
    inkplate.display()
    go_to_sleep()


# Ask a web address for JSON, as in "Show the weather"
def get_json(address):
    response = requests.get(address)
    if response.status_code != 200:
        response.close()
        return None
    data = response.json()
    response.close()
    return data


inkplate.begin()
inkplate.set_rotation(1)
inkplate.set_text_color(inkplate.BLACK)

# Read the battery first, while the Wi-Fi is still off and draws no current
volts = inkplate.read_battery()

# Try the Wi-Fi for up to 30 seconds
station.active(True)
station.connect(ssid, password)
tries = 0
while not station.isconnected() and tries < 60:
    time.sleep(0.5)
    tries += 1
if not station.isconnected():
    fail("No Wi-Fi")

# Find the city, then ask for its weather
place = get_json("https://geocoding-api.open-meteo.com/v1/search?count=1&name=" + CITY)
if place is None or "results" not in place:
    fail("Could not look up the city")
latitude = place["results"][0]["latitude"]
longitude = place["results"][0]["longitude"]

weather_url = (
    "https://api.open-meteo.com/v1/forecast?latitude={:.4f}&longitude={:.4f}"
    "&current=temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code&timezone=auto"
).format(latitude, longitude)
weather = get_json(weather_url)
if weather is None:
    fail("Could not get the weather")
temperature = weather["current"]["temperature_2m"]
humidity = int(weather["current"]["relative_humidity_2m"])
wind = weather["current"]["wind_speed_10m"]
code = weather["current"]["weather_code"]

# The time of this update, as Open-Meteo gives it: "2026-12-01T14:30". The last five characters are the time.
updated = weather["current"]["time"][-5:]

# The weather, as in "Show the weather"
inkplate.clear_display()
inkplate.set_text_size(4)
inkplate.print_text(80, 120, CITY)
inkplate.print_text(80, 250, "Temperature: {:.1f} C".format(temperature))
inkplate.print_text(80, 380, describe(code))
inkplate.print_text(80, 510, "Humidity: " + str(humidity) + " %")
inkplate.print_text(80, 640, "Wind: {:.1f} km/h".format(wind))

# A strip at the bottom: the battery in green, or red when it is low, and the time of the update
inkplate.fill_rect(0, 1000, 1600, 6, inkplate.BLACK)
inkplate.set_text_size(3)
inkplate.set_text_color(inkplate.RED if volts < 3.4 else inkplate.GREEN)
inkplate.print_text(80, 1110, "Battery: {:.2f} V".format(volts))
inkplate.set_text_color(inkplate.BLACK)
inkplate.print_text(800, 1110, "Updated " + updated + " (" + str(updates) + ")")

inkplate.display()
go_to_sleep()
