# Show the battery voltage of the Inkplate 6FLICK in big text, next to a battery picture.
# Connection: none. The measurement is on the board. A battery is optional.
# Board:      Soldered Inkplate 6FLICK, running the Inkplate MicroPython firmware
# Library:    inkplate6_flick, installed with mpremote mip

# Pull in the time module for the pauses, the Inkplate library, and the picture file that sits on the board
import time
from inkplate6_flick import Inkplate
from symbols import battery_symbol

# Partial update works in black and white mode only
inkplate = Inkplate(Inkplate.INKPLATE_1BIT)

# Start the display. begin() leaves the frame buffer empty and white.
inkplate.begin()

# Start from a clean, fully refreshed screen
inkplate.clear_display()
inkplate.display()

# The font from T1, four times its normal size
inkplate.set_text_size(4)

# Make every tenth update a full refresh, to clear the leftovers
inkplate.set_full_update_threshold(9)

while True:
    # Take the measurement
    battery = inkplate.read_battery()

    # Round it for the screen: two decimals
    battery_text = "{:.2f}".format(battery)

    # Redraw the screen: the picture, then the number to the right of it
    inkplate.clear_display()
    inkplate.draw_bitmap(263, 334, battery_symbol, 212, 90)
    inkplate.print_text(525, 331, battery_text + " V")

    # Send only what changed
    inkplate.partial_update()

    # Wait 10 seconds before the next measurement
    time.sleep(10)
