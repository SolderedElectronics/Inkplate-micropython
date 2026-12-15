# Write coloured text on coloured bands on the Inkplate 6COLOR.
# Connection: none, the screen is on the board. Power and upload over USB-C.
# Board:      Soldered Inkplate 6COLOR, running the Inkplate MicroPython firmware
# Library:    inkplate6_color, installed with mpremote mip

# Pull in the Inkplate library
from inkplate6_color import Inkplate

# The object that stands for the screen
inkplate = Inkplate()

# Start the display. begin() leaves the frame buffer empty and white.
inkplate.begin()
inkplate.set_text_size(2)

# Four bands, each 112 pixels tall, from the top of the screen to the bottom
inkplate.fill_rect(0, 0, 600, 112, inkplate.YELLOW)
inkplate.fill_rect(0, 112, 600, 112, inkplate.BLUE)
inkplate.fill_rect(0, 224, 600, 112, inkplate.RED)
inkplate.fill_rect(0, 336, 600, 112, inkplate.GREEN)

# The text goes on top of the bands, 32 pixels below the top of each one
inkplate.set_text_color(inkplate.BLACK)
inkplate.set_cursor(20, 32)
inkplate.print("Black on yellow")

inkplate.set_text_color(inkplate.WHITE)
inkplate.set_cursor(20, 144)
inkplate.print("White on blue")

inkplate.set_text_color(inkplate.YELLOW)
inkplate.set_cursor(20, 256)
inkplate.print("Yellow on red")

inkplate.set_text_color(inkplate.WHITE)
inkplate.set_cursor(20, 368)
inkplate.print("White on green")

# Send the frame buffer to the screen
inkplate.display()
