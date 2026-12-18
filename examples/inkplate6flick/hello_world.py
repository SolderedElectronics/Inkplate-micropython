# Show "Hello World!" on the Inkplate 6FLICK e-paper display.
# Connection: none, the screen is on the board. Power and upload over USB-C.
# Board:      Soldered Inkplate 6FLICK, running the Inkplate MicroPython firmware
# Library:    inkplate6_flick, installed with mpremote mip (see the Set up the board page)

# Pull in the Inkplate library
from inkplate6_flick import Inkplate

# Create the display object. INKPLATE_1BIT means black and white only.
inkplate = Inkplate(Inkplate.INKPLATE_1BIT)

# Start the display hardware. Call this once, at the start.
inkplate.begin()

# The empty frame buffer is white. begin() has already cleared it.

# Where the text starts: 10 pixels from the left, 10 from the top
inkplate.set_cursor(10, 10)

# The built-in letters are 24 pixels tall. Size 3 makes them three times bigger.
inkplate.set_text_size(3)

# Write the text into the frame buffer
inkplate.print("Hello World!")

# Send the frame buffer to the screen
inkplate.display()
