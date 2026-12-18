# Draw lines on the Inkplate 6FLICK by sliding a finger over the screen.
# Connection: none, the screen and the touchscreen are on the board. Power and upload over USB-C.
# Board:      Soldered Inkplate 6FLICK, running the Inkplate MicroPython firmware
# Library:    inkplate6_flick, installed with mpremote mip

# Pull in the Inkplate library, and time for the clock
from inkplate6_flick import Inkplate
import time

# Partial update works in black and white mode only
inkplate = Inkplate(Inkplate.INKPLATE_1BIT)

# Start from a white, fully refreshed screen
inkplate.begin()
inkplate.clear_display()
inkplate.display()

# Switch the touchscreen on
inkplate.ts_init()

# Room for the positions of two fingers
x = [0, 0]
y = [0, 0]

# Where the finger was last time, and whether it is still on the screen
last_x = 0
last_y = 0
finger_down = False

# Whether the frame buffer holds lines the screen does not show yet
new_lines = False

# When the screen was last updated, in milliseconds
last_update = time.ticks_ms()

while True:
    if inkplate.ts_available():
        fingers = inkplate.ts_get_data(x, y)

        if fingers > 0:
            # A new touch starts the line where the finger is
            if not finger_down:
                last_x = x[0]
                last_y = y[0]

            # A line from the last position to this one. Nothing clears the buffer, so the lines add up.
            inkplate.draw_line(last_x, last_y, x[0], y[0], inkplate.BLACK)
            last_x = x[0]
            last_y = y[0]
            finger_down = True
            new_lines = True
        else:
            # The finger left the screen, so the next touch starts a new line
            finger_down = False

    # Show the new lines at most every 300 ms, so the screen is not refreshing for every touch
    if new_lines and time.ticks_diff(time.ticks_ms(), last_update) >= 300:
        inkplate.partial_update()
        last_update = time.ticks_ms()
        new_lines = False
