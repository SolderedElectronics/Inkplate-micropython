# Show a colour picture from the microSD card on the Inkplate 6COLOR.
# Connection: a microSD card in the slot on the board, with a file called coastal-town.jpg on it.
# Picture:    A coastal town, from the Inkplate examples on GitHub, 600 x 448 pixels.
# Board:      Soldered Inkplate 6COLOR, running the Inkplate MicroPython firmware
# Library:    inkplate6_color, installed with mpremote mip

# Pull in the os module for files, and the Inkplate library
import os
from inkplate6_color import Inkplate

# The object that stands for the screen
inkplate = Inkplate()

# The name of the picture on the card. It can be a JPG, PNG or BMP file.
PICTURE_NAME = "/sd/coastal-town.jpg"

# Start the display. begin() leaves the frame buffer empty and white.
inkplate.begin()
inkplate.set_text_color(inkplate.BLACK)
inkplate.set_text_size(1)

# Mount the card, under the folder /sd. If it did not mount, say so.
inkplate.init_sd_card()
if "sd" not in os.listdir("/"):
    inkplate.print_text(20, 20, "SD card error!")
else:
    # Draw the picture with its top left corner at 0, 0, which fills the screen, because the
    # picture is 600 x 448 pixels. dither=True mixes the seven colours as dots.
    # If this fails, say so.
    try:
        inkplate.draw_image(PICTURE_NAME, 0, 0, dither=True)
    except OSError:
        inkplate.print_text(20, 20, "Could not open " + PICTURE_NAME)

# Send the frame buffer to the screen, then let the card sleep
inkplate.display()
inkplate.sd_card_sleep()
