"""A moon poster on the Inkplate 13: today's moon on a night sky, how much of it is lit,
the next full and new moon, and the moon for each of the next seven days.
Sets the clock from the internet on power-up, then sleeps until midnight and draws the next day.

Connection: none, the screen is on the board. Power and upload over USB-C. Needs Wi-Fi on power-up.
Board:      Soldered Inkplate 13, running the Inkplate MicroPython firmware
Library:    inkplate13spectra, installed with mpremote mip
Save it on the board as main.py, so it runs again after every wake-up.

Author: Borna Zelenika @ soldered.com
"""

import math
import random
import time
import machine
import network
import ntptime
from inkplate13_spectra import Inkplate

# Your Wi-Fi name and password
ssid = ""
password = ""

# Days from one new moon to the next, on average
MOON_MONTH = 29.530589

PHASE_NAMES = ["New moon", "Waxing crescent", "First quarter", "Waxing gibbous",
               "Full moon", "Waning gibbous", "Last quarter", "Waning crescent"]
WEEKDAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]
MONTHS = ["January", "February", "March", "April", "May", "June",
          "July", "August", "September", "October", "November", "December"]

inkplate = Inkplate()


# The last Sunday of a month, the day summer time starts or ends
def last_sunday(year, month):
    day = 31
    while time.gmtime(time.mktime((year, month, day, 0, 0, 0, 0, 0)))[6] != 6:
        day -= 1
    return day


# Central European Time is one hour ahead of UTC, and two in summer
def central_europe_offset(utc_seconds):
    year = time.gmtime(utc_seconds)[0]
    summer_start = time.mktime((year, 3, last_sunday(year, 3), 1, 0, 0, 0, 0))
    summer_end = time.mktime((year, 10, last_sunday(year, 10), 1, 0, 0, 0, 0))
    if summer_start <= utc_seconds < summer_end:
        return 2 * 3600
    return 1 * 3600


# Set the clock on the board from the internet, as in "Set the clock from the internet"
def set_clock_from_internet():
    station = network.WLAN(network.STA_IF)
    station.active(True)
    station.connect(ssid, password)
    tries = 0
    while not station.isconnected() and tries < 60:
        time.sleep(0.5)
        tries += 1
    if not station.isconnected():
        return False

    try:
        ntptime.settime()
        ok = True
    except OSError:
        ok = False

    if ok:
        utc_seconds = time.time()
        now = time.gmtime(utc_seconds + central_europe_offset(utc_seconds))
        weekday = (now[6] + 1) % 7
        inkplate.rtc_set_time(now[3], now[4], now[5])
        inkplate.rtc_set_date(weekday, now[2], now[1], now[0])

    station.disconnect()
    station.active(False)
    return ok


# The moon's age in days: how long ago the last new moon was
def moon_age(seconds):
    # A new moon that astronomers timed exactly: 6 January 2000 at 18:14
    known_new_moon = time.mktime((2000, 1, 6, 18, 14, 0, 0, 0))
    days = (seconds - known_new_moon) / 86400
    return days % MOON_MONTH


# Draw the moon as a dark disc, then paint the lit part of every row white
def draw_moon(centre_x, centre_y, radius, age):
    inkplate.fill_circle(centre_x, centre_y, radius, inkplate.BLACK)
    # Where the edge of the light sits, from 1 (none lit) through 0 (half) to -1 (all lit)
    edge = math.cos(2 * math.pi * age / MOON_MONTH)
    for dy in range(-radius, radius + 1):
        half_width = math.sqrt(radius * radius - dy * dy)
        light_edge = half_width * edge
        length = int(half_width - light_edge)
        if length <= 0:
            continue
        # Before full moon the right side is lit, after it the left side
        if age < MOON_MONTH / 2:
            start_x = int(centre_x + light_edge)
        else:
            start_x = int(centre_x - half_width)
        inkplate.fill_rect(start_x, centre_y + dy, length, 1, inkplate.WHITE)


inkplate.begin()
inkplate.set_rotation(1)

# Only a power-up needs the internet. After a timer wake-up the clock on the board still runs.
if machine.wake_reason() != machine.TIMER_WAKE:
    if not set_clock_from_internet():
        inkplate.clear_display()
        inkplate.set_text_color(inkplate.BLACK)
        inkplate.set_text_size(3)
        inkplate.print_text(80, 200, "No time from the internet")
        inkplate.display()
        machine.deepsleep()

# Read today's date from the clock on the board, and take noon of today as the moment to draw
data = inkplate.rtc_get_data()
noon = time.mktime((data["year"], data["month"], data["day"], 12, 0, 0, 0, 0))
age = moon_age(noon)

# 0 to 7: which eighth of the moon's month today falls in
phase = int(age / MOON_MONTH * 8 + 0.5) % 8
lit_percent = int((1 - math.cos(2 * math.pi * age / MOON_MONTH)) / 2 * 100 + 0.5)

# Days until the next full moon (age half a month) and the next new moon (age 0)
days_to_full = (MOON_MONTH / 2 - age) % MOON_MONTH
days_to_new = MOON_MONTH - age
full_date = time.localtime(noon + int(days_to_full * 86400))
new_date = time.localtime(noon + int(days_to_new * 86400))

# The night sky: blue, with small stars in random places
inkplate.fill_screen(inkplate.BLUE)
for i in range(150):
    star_colour = inkplate.YELLOW if random.randint(0, 3) == 0 else inkplate.WHITE
    inkplate.fill_circle(random.randint(0, 1599), random.randint(0, 799), random.randint(1, 3), star_colour)

# Today's moon, large, on the left
draw_moon(450, 450, 330, age)

# The text on the right
inkplate.set_text_color(inkplate.WHITE)
inkplate.set_text_size(2)
inkplate.print_text(900, 110, "{}, {} {} {}".format(WEEKDAYS[data["weekday"]], data["day"], MONTHS[data["month"] - 1], data["year"]))

inkplate.set_text_color(inkplate.YELLOW)
inkplate.set_text_size(3)
inkplate.print_text(900, 220, PHASE_NAMES[phase])

inkplate.set_text_color(inkplate.WHITE)
inkplate.set_text_size(2)
inkplate.print_text(900, 380, "{}% of it is lit".format(lit_percent))
inkplate.print_text(900, 460, "Day {} of 29.5".format(int(age)))
inkplate.print_text(900, 580, "Next full moon: {} {}".format(full_date[2], MONTHS[full_date[1] - 1]))
inkplate.print_text(900, 660, "Next new moon: {} {}".format(new_date[2], MONTHS[new_date[1] - 1]))

# A line, and under it the moon for each of the next seven days, at noon
inkplate.fill_rect(60, 840, 1480, 3, inkplate.WHITE)
for day in range(1, 8):
    moment = noon + day * 86400
    date = time.localtime(moment)
    x = 140 + (day - 1) * 220
    draw_moon(x, 960, 70, moon_age(moment))
    # time.localtime() counts weekdays from Monday as 0, so one more gives Sunday as 0
    inkplate.set_text_color(inkplate.WHITE)
    inkplate.print_text(x - 60, 1060, "{} {}".format(WEEKDAYS[(date[6] + 1) % 7], date[2]))

# A full refresh. The poster stays on the screen while the board sleeps.
inkplate.display()

# A window to catch the board awake, so you can upload a new script
time.sleep(10)

# Sleep until a few seconds past midnight, then draw the next day
data = inkplate.rtc_get_data()
seconds_to_midnight = (23 - data["hour"]) * 3600 + (59 - data["minute"]) * 60 + (60 - data["second"]) + 5
machine.deepsleep(seconds_to_midnight * 1000)
