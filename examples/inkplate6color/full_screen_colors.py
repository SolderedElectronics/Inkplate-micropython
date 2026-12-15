# Fill the screen of the Inkplate 6COLOR with its seven colours, as full-height bars.
# Connection: none, the screen is on the board. Power and upload over USB-C.
# Board:      Soldered Inkplate 6COLOR, running the Inkplate MicroPython firmware
# Library:    inkplate6_color, installed with mpremote mip

# Pull in the Inkplate library
from inkplate6_color import Inkplate

# The object that stands for the screen
inkplate = Inkplate()

# Start the display
inkplate.begin()

# Seven bars, each a seventh of the 600-pixel width and the full 448-pixel height.
# Each bar is 2 pixels wider than a seventh, so no white gap is left between two bars.
inkplate.fill_rect(0, 0, 600 // 7 + 2, 448, inkplate.BLACK)
inkplate.fill_rect(1 * 600 // 7, 0, 600 // 7 + 2, 448, inkplate.WHITE)
inkplate.fill_rect(2 * 600 // 7, 0, 600 // 7 + 2, 448, inkplate.GREEN)
inkplate.fill_rect(3 * 600 // 7, 0, 600 // 7 + 2, 448, inkplate.BLUE)
inkplate.fill_rect(4 * 600 // 7, 0, 600 // 7 + 2, 448, inkplate.RED)
inkplate.fill_rect(5 * 600 // 7, 0, 600 // 7 + 2, 448, inkplate.YELLOW)
inkplate.fill_rect(6 * 600 // 7, 0, 600 // 7 + 2, 448, inkplate.ORANGE)

# Send the frame buffer to the screen
inkplate.display()
