# Draw the ten basic shapes on the Inkplate 6FLICK, in black and white.
# Connection: none, the screen is on the board. Power and upload over USB-C.
# Board:      Soldered Inkplate 6FLICK, running the Inkplate MicroPython firmware
# Library:    inkplate6_flick, installed with mpremote mip

# Pull in the Inkplate library
from inkplate6_flick import Inkplate

# Black and white mode: a colour is inkplate.BLACK or inkplate.WHITE
inkplate = Inkplate(Inkplate.INKPLATE_1BIT)
BLACK = inkplate.BLACK

# Start the display. begin() leaves the frame buffer empty and white.
inkplate.begin()

# Row 1, the outlines. Every shape sits in its own column, and the middle of
# each one is on the line y = 230.

# draw_rect(x, y, width, height, colour): x, y is the top left corner.
inkplate.draw_rect(67, 165, 130, 130, BLACK)

# draw_circle(x, y, radius, colour): x, y is the centre.
inkplate.draw_circle(322, 230, 65, BLACK)

# draw_round_rect(x, y, width, height, radius, colour): a rectangle with round corners.
inkplate.draw_round_rect(447, 165, 130, 130, 26, BLACK)

# draw_triangle(x1, y1, x2, y2, x3, y3, colour): joins three points.
inkplate.draw_triangle(702, 165, 637, 295, 767, 295, BLACK)

# draw_line(x1, y1, x2, y2, colour): joins two points.
inkplate.draw_line(827, 295, 957, 165, BLACK)

# Row 2, the solid shapes. They have the same sizes as the outlines above,
# and the middle of each one is on the line y = 530.
inkplate.fill_rect(67, 465, 130, 130, BLACK)
inkplate.fill_circle(322, 530, 65, BLACK)
inkplate.fill_round_rect(447, 465, 130, 130, 26, BLACK)
inkplate.fill_triangle(702, 465, 637, 595, 767, 595, BLACK)

# draw_pixel(x, y, colour) sets a single pixel, which is tiny, so five of them
# make a small plus.
inkplate.draw_pixel(892, 530, BLACK)
inkplate.draw_pixel(884, 530, BLACK)
inkplate.draw_pixel(900, 530, BLACK)
inkplate.draw_pixel(892, 522, BLACK)
inkplate.draw_pixel(892, 538, BLACK)

# Send the frame buffer to the screen
inkplate.display()
