"""A weather station on the Inkplate 13: the weather now, the next six hours and the next
seven days from Open-Meteo, then deep sleep for 30 minutes.

The MicroPython version of the Inkplate13SPECTRA_OpenMeteo_Weather_Station Arduino example.

Connection: none, the screen is on the board. Power over USB-C or a Li-ion battery. Needs Wi-Fi.
Board:      Soldered Inkplate 13, running the Inkplate MicroPython firmware
Library:    inkplate13spectra, installed with mpremote mip
Files:      copy main.py, gui.py, network_functions.py, icons.py and the fonts
            free_sans_24px.py, free_sans_32px.py and free_sans_bold_48px.py to the board.

Author: Borna Zelenika @ soldered.com
"""

import time
import machine
import network
import ntptime
from inkplate13_spectra import Inkplate
from gui import Gui
from network_functions import fetch_weather_data

# --- Wi-Fi ---
ssid = ""
password = ""

# --- User and location ---
MY_USERNAME = "Soldered"  # the name shown on the screen
MY_CITY = "Osijek"        # the city name shown on the screen
TIME_ZONE = 1             # hours from UTC: 1 for Osijek, -4 for New York City
LATITUDE = 45.5550
LONGITUDE = 18.6955
METRIC_UNITS = True       # False gives Fahrenheit, mph and inches

# --- Deep sleep: wake every 30 minutes ---
SLEEP_MS = 30 * 60 * 1000

inkplate = Inkplate()
inkplate.begin()
inkplate.set_rotation(1)
inkplate.clear_display()
gui = Gui(inkplate)

# Try the Wi-Fi for up to 30 seconds
station = network.WLAN(network.STA_IF)
station.active(True)
station.connect(ssid, password)
start = time.ticks_ms()
while not station.isconnected() and time.ticks_diff(time.ticks_ms(), start) < 30000:
    time.sleep(0.5)

if not station.isconnected():
    gui.wifi_error()
else:
    # The time from the internet, for the date, the day names and the current hour
    try:
        ntptime.settime()
    except OSError:
        pass

    gui.voltage = inkplate.read_battery()
    data = fetch_weather_data(LATITUDE, LONGITUDE, METRIC_UNITS, TIME_ZONE)
    if data is None:
        gui.api_error()
    else:
        gui.draw_background()
        gui.display_weather_data(data, MY_CITY, MY_USERNAME)

station.disconnect()
station.active(False)

# A window to catch the board awake, so you can upload a new script
time.sleep(10)

# Sleep to save power. The board wakes in 30 minutes and runs main.py again.
machine.deepsleep(SLEEP_MS)
