# Make the Inkplate 6FLICK frontlight brighter and dimmer, over and over.
# Connection: none, the frontlight is on the board. Power and upload over USB-C.
# Board:      Soldered Inkplate 6FLICK, running the Inkplate MicroPython firmware
# Library:    inkplate6_flick, installed with mpremote mip

# Pull in the time module for the pauses, and the Inkplate library
import time
from inkplate6_flick import Inkplate

# Black and white mode: a colour is BLACK or WHITE
inkplate = Inkplate(Inkplate.INKPLATE_1BIT)

# Something to read under the light
inkplate.begin()
inkplate.clear_display()
inkplate.set_text_size(5)
inkplate.set_cursor(260, 319)
inkplate.print("Frontlight")
inkplate.display()

# Switch the frontlight on
inkplate.set_frontlight(True)

while True:
    # From off to the brightest, one step every 50 ms
    for level in range(0, 64):
        inkplate.set_frontlight_brightness(level)
        print(level)
        time.sleep_ms(50)

    # And back down to off
    for level in range(63, -1, -1):
        inkplate.set_frontlight_brightness(level)
        print(level)
        time.sleep_ms(50)
