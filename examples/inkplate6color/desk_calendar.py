# A desk calendar on the Inkplate 6COLOR: today's date in large type and the whole month beside it.
# Sets the clock from the internet on power-up, then sleeps until the clock's alarm wakes it at midnight.
# Connection: none, the screen and the clock are on the board. Power and upload over USB-C. Needs Wi-Fi on power-up.
# Board:      Soldered Inkplate 6COLOR, running the Inkplate MicroPython firmware
# Library:    inkplate6_color, installed with mpremote mip
# Save it on the board as main.py, so it runs again after every wake-up.

import time
import machine
import esp32
import network
import ntptime
from machine import Pin
from inkplate6_color import Inkplate

# Your Wi-Fi name and password
ssid = ""
password = ""

WEEKDAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
MONTHS = [
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
]
DAY_LETTERS = ["Mo", "Tu", "We", "Th", "Fr", "Sa", "Su"]

# The month grid: where it starts and how big one day is
GRID_X = 268
GRID_Y = 112
CELL_WIDTH = 46
CELL_HEIGHT = 52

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


# Set the clock on the board from the internet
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
        # MicroPython counts the weekday from Monday (0), the clock on the board from Sunday (0)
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

# The alarm that woke the board keeps the INT pin low until its flag is cleared
inkplate.rtc_clear_alarm_flag()

# Only a power-up needs the internet. After the alarm the clock on the board is still right.
if machine.wake_reason() != machine.EXT0_WAKE:
    if not set_clock_from_internet():
        print("No time from the internet")
        inkplate.clear_display()
        inkplate.set_text_color(inkplate.BLACK)
        inkplate.set_text_size(2)
        inkplate.print_text(40, 200, "No time from the internet")
        inkplate.display()
        machine.deepsleep()

# Read today's date from the clock on the board
data = inkplate.rtc_get_data()
weekday = data["weekday"]  # 0 is Sunday
day = data["day"]
month = data["month"]
year = data["year"]
print("Drawing", WEEKDAYS[weekday], day, MONTHS[month - 1], year)

inkplate.clear_display()

# The left side: the weekday, the day in large red numbers, then the month and the year
inkplate.set_text_color(inkplate.BLACK)
inkplate.set_text_size(1)
inkplate.print_text(24, 112, WEEKDAYS[weekday])

inkplate.set_text_color(inkplate.RED)
inkplate.set_text_size(5)
inkplate.print_text(18, 155, str(day))

inkplate.set_text_color(inkplate.BLACK)
inkplate.set_text_size(1)
inkplate.print_text(24, 300, MONTHS[month - 1] + " " + str(year))

# A blue line between the two sides
inkplate.fill_rect(246, 40, 3, 368, inkplate.BLUE)

# The letters of the week above the grid, Monday first, the weekend in blue
inkplate.set_text_size(1)
for column in range(7):
    inkplate.set_text_color(inkplate.BLUE if column >= 5 else inkplate.BLACK)
    inkplate.print_text(GRID_X + column * CELL_WIDTH + 11, GRID_Y - 36, DAY_LETTERS[column])

# Which weekday the 1st falls on, counted from Monday (0) to Sunday (6)
first_weekday = (weekday - (day - 1) % 7 + 7) % 7
column = (first_weekday + 6) % 7
row = 0

for date in range(1, days_in_month(month, year) + 1):
    x = GRID_X + column * CELL_WIDTH
    y = GRID_Y + row * CELL_HEIGHT

    # Today gets a red circle with a white number on it
    if date == day:
        inkplate.fill_circle(x + 22, y + 15, 20, inkplate.RED)
        inkplate.set_text_color(inkplate.WHITE)
    else:
        inkplate.set_text_color(inkplate.BLUE if column >= 5 else inkplate.BLACK)
    inkplate.print_text(x + (17 if date < 10 else 11), y + 5, str(date))

    # The next day goes one column on, and after Sunday a new row starts
    column += 1
    if column == 7:
        column = 0
        row += 1

# A full refresh. The calendar stays on the screen while the board sleeps.
inkplate.display()

# A window to catch the board awake, so you can upload a new script
time.sleep(10)

# The alarm goes off when the clock shows 00:00:00. The day and the weekday are left out of it.
inkplate.rtc_set_alarm(second=0, minute=0, hour=0)

# Sleep until the clock's alarm pulls GPIO 39 LOW
esp32.wake_on_ext0(pin=Pin(39), level=esp32.WAKEUP_ALL_LOW)
machine.deepsleep()
