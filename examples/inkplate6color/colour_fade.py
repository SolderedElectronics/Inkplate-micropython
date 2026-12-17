# Fade the Inkplate 6COLOR screen from white on the left to black on the right through all seven inks.
# Every column of pixels mixes two inks from single pixels with ordered dithering, so the fade has no steps.
# Connection: none, the screen is on the board. Power and upload over USB-C.
# Board:      Soldered Inkplate 6COLOR, running the Inkplate MicroPython firmware
# Library:    inkplate6_color, installed with mpremote mip

import time
from inkplate6_color import Inkplate

inkplate = Inkplate()

# The seven inks from the lightest to the darkest, and how many pixels wide each fade to the next ink is.
# The fades from orange to red and from red to green get the most room. Together they fill all 600 pixels.
CHAIN = [
    inkplate.WHITE,
    inkplate.YELLOW,
    inkplate.ORANGE,
    inkplate.RED,
    inkplate.GREEN,
    inkplate.BLUE,
    inkplate.BLACK,
]
FADE_WIDTH = [70, 80, 130, 130, 110, 80]

# The 8 x 8 threshold table of ordered dithering. Every number from 0 to 63 appears once,
# spread out so that the pixels a mix switches over are never bunched together.
BAYER = [
    [0, 32, 8, 40, 2, 34, 10, 42],
    [48, 16, 56, 24, 50, 18, 58, 26],
    [12, 44, 4, 36, 14, 46, 6, 38],
    [60, 28, 52, 20, 62, 30, 54, 22],
    [3, 35, 11, 43, 1, 33, 9, 41],
    [51, 19, 59, 27, 49, 17, 57, 25],
    [15, 47, 7, 39, 13, 45, 5, 37],
    [63, 31, 55, 23, 61, 29, 53, 21],
]


# Fill one column of pixels with colour B on `amount` sixty-fourths of its pixels, and colour A on the rest
def fill_column(x, colour_a, colour_b, amount):
    for y in range(448):
        # The pixel's place in the table repeats every 8 pixels, across and down
        if BAYER[y % 8][x % 8] < amount:
            inkplate.draw_pixel(x, y, colour_b)
        else:
            inkplate.draw_pixel(x, y, colour_a)


inkplate.begin()
inkplate.clear_display()
start = time.ticks_ms()

# Six fades, one from each ink to the next darker one. Across a fade the amount of the second ink
# grows from 0 to 63 sixty-fourths, so every column is a little darker than the one before.
x = 0
for i in range(6):
    for column in range(FADE_WIDTH[i]):
        amount = column * 64 // FADE_WIDTH[i]
        fill_column(x, CHAIN[i], CHAIN[i + 1], amount)
        x += 1

print("Drew the fade in", time.ticks_diff(time.ticks_ms(), start), "ms")
inkplate.display()
