"""A desk calendar on the Inkplate 13: today's date in large type and the whole month beside it.
Sets the clock from the internet on power-up, then sleeps until midnight and draws the next day.

Connection: none, the screen is on the board. Power and upload over USB-C. Needs Wi-Fi on power-up.
Board:      Soldered Inkplate 13, running the Inkplate MicroPython firmware
Library:    inkplate13spectra, installed with mpremote mip
Save it on the board as main.py, so it runs again after every wake-up.

Author: Borna Zelenika @ soldered.com
"""

import time
import machine
import network
import ntptime
from inkplate13_spectra import Inkplate

# Your Wi-Fi name and password
ssid = ""
password = ""

WEEKDAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
MONTHS = ["January", "February", "March", "April", "May", "June",
          "July", "August", "September", "October", "November", "December"]
DAY_LETTERS = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]

# The month grid: where it starts and how big one day is
GRID_X = 820
GRID_Y = 300
CELL_WIDTH = 110
CELL_HEIGHT = 140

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


# How many days a month has. February has 29 in a leap year.
def days_in_month(month, year):
    days = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    if month == 2 and year % 4 == 0:
        return 29
    return days[month - 1]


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

# Read today's date from the clock on the board
data = inkplate.rtc_get_data()
weekday = data["weekday"]  # 0 is Sunday
day = data["day"]
month = data["month"]
year = data["year"]

inkplate.clear_display()

# The left half: the weekday, the day in large red numbers, then the month and the year
inkplate.set_text_color(inkplate.BLACK)
inkplate.set_text_size(5)
inkplate.print_text(80, 220, WEEKDAYS[weekday])

inkplate.set_text_color(inkplate.RED)
inkplate.set_text_size(16)
inkplate.print_text(60, 360, str(day))

inkplate.set_text_color(inkplate.BLACK)
inkplate.set_text_size(4)
inkplate.print_text(80, 820, MONTHS[month - 1] + " " + str(year))

# A blue line between the two halves
inkplate.fill_rect(760, 80, 6, 1040, inkplate.BLUE)

# The letters of the week above the grid, Monday first
inkplate.set_text_size(2)
for column in range(7):
    inkplate.set_text_color(inkplate.BLUE if column >= 5 else inkplate.BLACK)
    inkplate.print_text(GRID_X + column * CELL_WIDTH + 20, GRID_Y - 70, DAY_LETTERS[column])

# Which weekday the 1st falls on, counted from Monday (0) to Sunday (6)
first_weekday = (weekday - (day - 1) % 7 + 7) % 7
column = (first_weekday + 6) % 7
row = 0

for date in range(1, days_in_month(month, year) + 1):
    x = GRID_X + column * CELL_WIDTH
    y = GRID_Y + row * CELL_HEIGHT

    # Today gets a red circle with a white number on it
    if date == day:
        inkplate.fill_circle(x + 45, y + 55, 50, inkplate.RED)
        inkplate.set_text_color(inkplate.WHITE)
    else:
        inkplate.set_text_color(inkplate.BLUE if column >= 5 else inkplate.BLACK)
    inkplate.print_text(x + (32 if date < 10 else 18), y + 31, str(date))

    # The next day goes one column on, and after Sunday a new row starts
    column += 1
    if column == 7:
        column = 0
        row += 1

# A full refresh. The calendar stays on the screen while the board sleeps.
inkplate.display()

# A window to catch the board awake, so you can upload a new script
time.sleep(10)

# Sleep until a few seconds past midnight, then draw the next day
data = inkplate.rtc_get_data()
seconds_to_midnight = (23 - data["hour"]) * 3600 + (59 - data["minute"]) * 60 + (60 - data["second"]) + 5
machine.deepsleep(seconds_to_midnight * 1000)
