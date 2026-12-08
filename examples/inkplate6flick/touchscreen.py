# Print the position of every touch on the Inkplate 6FLICK to the terminal.
# Connection: none, the screen and the touchscreen are on the board. Power and upload over USB-C.
# Board:      Soldered Inkplate 6FLICK, running the Inkplate MicroPython firmware
# Library:    inkplate6_flick, installed with mpremote mip

# Pull in the Inkplate library
from inkplate6_flick import Inkplate

# Black and white mode: a colour is BLACK or WHITE
inkplate = Inkplate(Inkplate.INKPLATE_1BIT)

# Write the text and send it to the screen
inkplate.begin()
inkplate.clear_display()
inkplate.set_text_size(4)
inkplate.set_cursor(170, 341)
inkplate.print("Touch the screen")
inkplate.display()

# Switch the touchscreen on. ts_init() answers False if the chip did not answer,
# and then the script stops here.
if not inkplate.ts_init():
    print("The touchscreen did not start")
    raise SystemExit
print("Touch the screen")

# Room for the positions of two fingers
x = [0, 0]
y = [0, 0]

while True:
    # Do something only when the touchscreen has news: a touch, a move or a lift
    if inkplate.ts_available():
        # Read the positions. fingers is how many fingers are on the screen.
        fingers = inkplate.ts_get_data(x, y)

        if fingers == 0:
            print("Released")
        else:
            # One position for every finger
            line = "Fingers: " + str(fingers)
            for i in range(fingers):
                line = line + "   x = " + str(x[i]) + ", y = " + str(y[i])
            print(line)
