# Mix new colours from chessboards of two colours on the Inkplate 6COLOR.
# Connection: none, the screen is on the board. Power and upload over USB-C.
# Board:      Soldered Inkplate 6COLOR, running the Inkplate MicroPython firmware
# Library:    inkplate6_color, installed with mpremote mip

# Pull in the Inkplate library
from inkplate6_color import Inkplate

# The object that stands for the screen
inkplate = Inkplate()


# Fill a square with a chessboard of single pixels in two colours.
# left, top: the top left corner. size: the width and height. first, second: the two colours.
def fill_chessboard(left, top, size, first, second):
    for y in range(top, top + size):
        for x in range(left, left + size):
            # An even x + y gets the first colour, an odd one the second
            if (x + y) % 2 == 0:
                inkplate.draw_pixel(x, y, first)
            else:
                inkplate.draw_pixel(x, y, second)


# Start the display. begin() leaves the frame buffer empty and white.
inkplate.begin()
inkplate.set_text_color(inkplate.BLACK)
inkplate.set_text_size(1)

# Row 1: three squares, 140 pixels wide and 45 apart
fill_chessboard(45, 30, 140, inkplate.RED, inkplate.YELLOW)
fill_chessboard(230, 30, 140, inkplate.BLUE, inkplate.WHITE)
fill_chessboard(415, 30, 140, inkplate.BLACK, inkplate.WHITE)

# Row 2: three more squares under them
fill_chessboard(45, 240, 140, inkplate.RED, inkplate.WHITE)
fill_chessboard(230, 240, 140, inkplate.GREEN, inkplate.YELLOW)
fill_chessboard(415, 240, 140, inkplate.RED, inkplate.BLUE)

# The two colours of each square, written under it
inkplate.set_cursor(45, 178)
inkplate.print("Red, yellow")
inkplate.set_cursor(230, 178)
inkplate.print("Blue, white")
inkplate.set_cursor(415, 178)
inkplate.print("Black, white")
inkplate.set_cursor(45, 388)
inkplate.print("Red, white")
inkplate.set_cursor(230, 388)
inkplate.print("Green, yellow")
inkplate.set_cursor(415, 388)
inkplate.print("Red, blue")

# Send the frame buffer to the screen
inkplate.display()
