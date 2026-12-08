# A button on the Inkplate 6FLICK screen that counts how often it is pressed.
# Connection: none, the screen and the touchscreen are on the board. Power and upload over USB-C.
# Board:      Soldered Inkplate 6FLICK, running the Inkplate MicroPython firmware
# Library:    inkplate6_flick, installed with mpremote mip

# Pull in the time module for the pause, and the Inkplate library
import time
from inkplate6_flick import Inkplate

# Partial update works in black and white mode only
inkplate = Inkplate(Inkplate.INKPLATE_1BIT)

# The button's rectangle: top left corner, width and height. The picture and the
# touch check both use these numbers, so they always match.
BUTTON_X = 362
BUTTON_Y = 200
BUTTON_W = 300
BUTTON_H = 150

# How many times the button has been pressed
presses = 0


# Draw the line with the number of presses into the frame buffer
def show_presses():
    global presses
    # Paint the strip white first, so the old number does not show through
    inkplate.fill_rect(0, 440, 1024, 80, inkplate.WHITE)
    inkplate.set_text_color(inkplate.BLACK)
    inkplate.set_cursor(362, 460)
    inkplate.print("Presses: " + str(presses))


inkplate.begin()
inkplate.clear_display()
inkplate.set_text_size(2)

# The button: a black rectangle with round corners and a white word on it
inkplate.fill_round_rect(BUTTON_X, BUTTON_Y, BUTTON_W, BUTTON_H, 20, inkplate.BLACK)
inkplate.set_text_color(inkplate.WHITE)
inkplate.set_cursor(BUTTON_X + 95, BUTTON_Y + 50)
inkplate.print("Press")

# The counter, then one full refresh to start the partial updates from
show_presses()
inkplate.display()

# Switch the touchscreen on
inkplate.ts_init()

while True:
    # Is a finger touching inside the button?
    if inkplate.touch_in_area(BUTTON_X, BUTTON_Y, BUTTON_W, BUTTON_H):
        presses = presses + 1
        show_presses()
        inkplate.partial_update()

        # Give the finger time to lift, so one press counts once
        time.sleep(0.3)
