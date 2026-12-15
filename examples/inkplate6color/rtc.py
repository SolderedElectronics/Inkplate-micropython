# Show a clock on the Inkplate 6COLOR, using the real-time clock on the board.
# The clock is set to the time of your computer.
# Connection: none. The RTC is on the board.
# Board:      Soldered Inkplate 6COLOR, running the Inkplate MicroPython firmware
# Library:    inkplate6_color, installed with mpremote mip
# Run it with:  python -m mpremote rtc --set run clock.py

# Pull in the time module and the Inkplate library
import time
from inkplate6_color import Inkplate

# The names of the weekdays, in the same order as the numbers: 0 is Sunday
WEEKDAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]

# The object that stands for the screen
inkplate = Inkplate()

# Start the display
inkplate.begin()

# Black text in the font from T1, three times its normal size
inkplate.set_text_color(inkplate.BLACK)
inkplate.set_text_size(3)

# "rtc --set" has put the time of your computer into the board's own clock. Read it.
# The tuple holds the year, month, day, hour, minute, second and weekday.
now = time.localtime()

# MicroPython counts the weekday from Monday = 0. The RTC counts from Sunday = 0.
weekday = (now[6] + 1) % 7

# Send the time and the date to the RTC
inkplate.rtc_set_time(now[3], now[4], now[5])
inkplate.rtc_set_date(weekday, now[2], now[1], now[0])

while True:
    # Read the time and date back from the RTC
    data = inkplate.rtc_get_data()
    inkplate.clear_display()

    # {:02d} prints a number with at least two digits, so 7 shows as 07
    time_text = "{:02d}:{:02d}".format(data["hour"], data["minute"])
    date_text = "{:02d}.{:02d}.{}".format(data["day"], data["month"], data["year"])

    # The time, the weekday and the date
    inkplate.print_text(120, 60, time_text)
    inkplate.print_text(120, 180, WEEKDAYS[data["weekday"]])
    inkplate.print_text(120, 300, date_text)

    # Send the frame buffer to the screen
    inkplate.display()

    # Keep asking the RTC until the minute has changed, then draw again
    shown_minute = data["minute"]
    while inkplate.rtc_get_data()["minute"] == shown_minute:
        time.sleep_ms(500)
