# Show the battery voltage of the Inkplate 6COLOR in big text, next to a battery picture.
# Connection: none. The measurement is on the board. A battery is optional.
# Board:      Soldered Inkplate 6COLOR, running the Inkplate MicroPython firmware
# Library:    inkplate6_color, installed with mpremote mip

# Pull in the time module for the pauses, the Inkplate library, and the picture file that sits on the board
import time
from inkplate6_color import Inkplate
from symbols import battery_symbol

# The object that stands for the screen
inkplate = Inkplate()

# Start the display
inkplate.begin()

# Black text in the font from T1, three times its normal size
inkplate.set_text_color(inkplate.BLACK)
inkplate.set_text_size(3)

while True:
    # Take the measurement
    battery = inkplate.read_battery()

    # Round it for the screen: two decimals
    battery_text = "{:.2f}".format(battery)

    # Redraw the screen: the picture, then the number to the right of it
    inkplate.clear_display()
    inkplate.draw_bitmap(60, 179, battery_symbol, 212, 90, inkplate.BLACK)
    inkplate.print_text(300, 186, battery_text + " V")

    # Send the frame buffer to the screen
    inkplate.display()

    # Wait 10 minutes before the next measurement
    time.sleep(600)
