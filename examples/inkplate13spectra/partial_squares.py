"""Fill the Inkplate 13 with a grid of coloured squares, then give one square
at a time a new colour with a partial update.

Connection: none, the screen is on the board. Power and upload over USB-C.
Board:      Soldered Inkplate 13, running the Inkplate MicroPython firmware
Library:    inkplate13spectra, installed with mpremote mip

Author: Borna Zelenika @ soldered.com
"""

import time
import random
from inkplate13_spectra import Inkplate

# Display dimensions with rotation 1
DISPLAY_W = 1600
DISPLAY_H = 1200

# Square size and grid dimensions
SQUARE_SIZE = 200
GRID_COLS = DISPLAY_W // SQUARE_SIZE  # 8
GRID_ROWS = DISPLAY_H // SQUARE_SIZE  # 6

# The six colours, 0 to 5: black, white, yellow, red, blue, green
COLOR_COUNT = 6

inkplate = Inkplate()
inkplate.begin()
inkplate.set_rotation(1)
inkplate.clear_display()

# The current colour of every square, so we can pick a different one
square_color = [[0] * GRID_ROWS for _ in range(GRID_COLS)]

# Fill each square with an initial colour, cycling through the palette
for col in range(GRID_COLS):
    for row in range(GRID_ROWS):
        color = (col + row) % COLOR_COUNT
        square_color[col][row] = color
        inkplate.fill_rect(col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE, color)

inkplate.display()

print("Initial grid drawn. Waiting 5 seconds before partial updates begin.")
time.sleep(5)

while True:
    # Pick a random square
    col = random.randint(0, GRID_COLS - 1)
    row = random.randint(0, GRID_ROWS - 1)

    # Pick a different colour than the current one
    current = square_color[col][row]
    new_color = current
    while new_color == current:
        new_color = random.randint(0, COLOR_COUNT - 1)
    square_color[col][row] = new_color

    # Update the frame buffer for just this square
    inkplate.fill_rect(col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE, new_color)

    # Refresh only the changed square, and keep the panel on for the next call
    inkplate.display_partial(col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE, True)

    print("Updated square ({}, {}) to colour {}".format(col, row, new_color))

    # 3 second delay between refreshes
    time.sleep(3)
