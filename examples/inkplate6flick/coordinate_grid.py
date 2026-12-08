# Draw a dotted grid with numbers on the Inkplate 6FLICK, to see how the coordinates map to pixels.
# Connection: none, the screen is on the board. Power and upload over USB-C.
# Board:      Soldered Inkplate 6FLICK, running the Inkplate MicroPython firmware
# Library:    inkplate6_flick, installed with mpremote mip

# Pull in the Inkplate library
from inkplate6_flick import Inkplate

# Black and white mode: a colour is inkplate.BLACK or inkplate.WHITE
inkplate = Inkplate(Inkplate.INKPLATE_1BIT)

# Start the display. begin() leaves the frame buffer empty and white.
inkplate.begin()
inkplate.set_text_size(1)

# A vertical dotted line every 100 pixels, up to 900. A number at 1000 would not fit before the
# right edge at 1023. draw_pixel(x, y, colour) sets one pixel, and
# a pixel every 8 pixels down the screen makes a dotted line.
for x in range(100, 1000, 100):
    for y in range(0, 758, 8):
        inkplate.draw_pixel(x, y, inkplate.BLACK)

# The same for the horizontal lines
for y in range(100, 758, 100):
    for x in range(0, 1024, 8):
        inkplate.draw_pixel(x, y, inkplate.BLACK)

# The x numbers along the top edge, one every 100 pixels, and the y numbers down the
# left edge. Each number starts a few pixels right of and below the position it names.
for x in range(0, 1000, 100):
    inkplate.set_cursor(x + 4, 4)
    inkplate.print(str(x))
for y in range(100, 758, 100):
    inkplate.set_cursor(4, y + 4)
    inkplate.print(str(y))

# Send the frame buffer to the screen
inkplate.display()
