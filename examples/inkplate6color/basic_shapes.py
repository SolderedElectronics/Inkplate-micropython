# Draw the ten basic shapes on the Inkplate 6COLOR, in colour.
# Connection: none, the screen is on the board. Power and upload over USB-C.
# Board:      Soldered Inkplate 6COLOR, running the Inkplate MicroPython firmware
# Library:    inkplate6_color, installed with mpremote mip

# Pull in the Inkplate library
from inkplate6_color import Inkplate

# The object that stands for the screen
inkplate = Inkplate()

# Start the display. begin() leaves the frame buffer empty and white.
inkplate.begin()

# Row 1, the outlines. Every shape sits in its own column, and the middle of
# each one is on the line y = 130.

# draw_rect(x, y, width, height, colour): x, y is the top left corner.
inkplate.draw_rect(30, 90, 80, 80, inkplate.RED)

# draw_circle(x, y, radius, colour): x, y is the centre.
inkplate.draw_circle(185, 130, 40, inkplate.GREEN)

# draw_round_rect(x, y, width, height, radius, colour): a rectangle with round corners.
inkplate.draw_round_rect(260, 90, 80, 80, 16, inkplate.BLUE)

# draw_triangle(x1, y1, x2, y2, x3, y3, colour): joins three points.
inkplate.draw_triangle(415, 90, 375, 170, 455, 170, inkplate.ORANGE)

# draw_line(x1, y1, x2, y2, colour): joins two points.
inkplate.draw_line(490, 170, 570, 90, inkplate.BLACK)

# Row 2, the solid shapes. They have the same sizes and colours as the outlines
# above, and the middle of each one is on the line y = 320.
inkplate.fill_rect(30, 280, 80, 80, inkplate.RED)
inkplate.fill_circle(185, 320, 40, inkplate.GREEN)
inkplate.fill_round_rect(260, 280, 80, 80, 16, inkplate.BLUE)
inkplate.fill_triangle(415, 280, 375, 360, 455, 360, inkplate.ORANGE)

# draw_pixel(x, y, colour) sets a single pixel, which is tiny, so five of them
# make a small plus.
inkplate.draw_pixel(530, 320, inkplate.BLACK)
inkplate.draw_pixel(522, 320, inkplate.BLACK)
inkplate.draw_pixel(538, 320, inkplate.BLACK)
inkplate.draw_pixel(530, 312, inkplate.BLACK)
inkplate.draw_pixel(530, 328, inkplate.BLACK)

# Send the frame buffer to the screen
inkplate.display()
