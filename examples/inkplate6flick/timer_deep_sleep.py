# Show a wake-up counter on the Inkplate 6FLICK, then sleep for 20 seconds.
# Connection: none, the screen is on the board. Power and upload over USB-C.
# Board:      Soldered Inkplate 6FLICK, running the Inkplate MicroPython firmware
# Library:    inkplate6_flick, installed with mpremote mip
# Save it on the board as main.py, so it runs again after every wake-up.

import time
import machine
from inkplate6_flick import Inkplate

# How long to sleep, in milliseconds
SLEEP_MS = 20000

# RTC memory keeps its content through deep sleep
rtc = machine.RTC()

# Read the old count. On the first start the memory is empty, so we start at 1.
saved = rtc.memory()
if saved:
    wake_count = int(saved.decode()) + 1
else:
    wake_count = 1

# Store the new count, as bytes
rtc.memory(str(wake_count).encode())

inkplate = Inkplate(Inkplate.INKPLATE_1BIT)
inkplate.begin()

# Draw the counter
inkplate.clear_display()
inkplate.set_text_size(4)
inkplate.set_cursor(110, 331)
inkplate.print("Wake-up number " + str(wake_count))

# A full refresh. The picture stays on the screen while the board sleeps.
inkplate.display()

# A window to catch the board awake, so you can upload a new script
time.sleep(10)

# Go to sleep. The board restarts from the top when the time is up.
machine.deepsleep(SLEEP_MS)
