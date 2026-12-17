# Show one photo four times on the Inkplate 6COLOR: without dithering and with three dithering kernels,
# so you can compare how each one mixes the seven colours.
# Connection: none. Needs a Wi-Fi network.
# Picture:    A coastal town, 288 x 192 pixels, to fit a quarter of the screen.
# Board:      Soldered Inkplate 6COLOR, running the Inkplate MicroPython firmware
# Library:    inkplate6_color, installed with mpremote mip

import time
import network
from inkplate6_color import Inkplate

# The name and the password of your Wi-Fi network
ssid = ""
password = ""

# The web address of the picture
PICTURE_URL = "https://learn.soldered.com/inkplate-6color-advanced/files/coastal-town-small.jpg"

# The four ways to draw it, one for each quarter of the screen: the name, dithering on or off,
# and the kernel: 0 Floyd-Steinberg, 1 Jarvis-Judice-Ninke, 2 Stucki, 3 Burkes
WAYS = [
    ("No dither", False, 0),
    ("Floyd-Steinberg", True, 0),
    ("Jarvis-Judice-Ninke", True, 1),
    ("Stucki", True, 2),
]

inkplate = Inkplate()
inkplate.begin()
inkplate.set_text_size(1)
inkplate.set_text_color(inkplate.BLACK)

# Join the Wi-Fi network
station = network.WLAN(network.STA_IF)
station.active(True)
station.connect(ssid, password)
while not station.isconnected():
    time.sleep(0.5)
time.sleep(2)

for i in range(4):
    name, dither, kernel = WAYS[i]

    # The quarter of the screen: left or right, top or bottom
    x = (i % 2) * 300
    y = (i // 2) * 224

    # The name above the picture
    inkplate.print_text(x + 6, y, name)

    # Draw the picture under the name with this kernel
    start = time.ticks_ms()
    try:
        inkplate.draw_image(PICTURE_URL, x + 6, y + 26, dither=dither, kernel_type=kernel)
        print(name + ":", time.ticks_diff(time.ticks_ms(), start), "ms")
    except OSError:
        print(name + ": could not download the picture")

# Send the frame buffer to the screen, then turn the Wi-Fi off to save power
inkplate.display()
station.active(False)
