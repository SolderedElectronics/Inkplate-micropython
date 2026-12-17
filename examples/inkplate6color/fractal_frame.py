# Draw the Mandelbrot set in the seven colours of the Inkplate 6COLOR, a different part of it on every wake-up.
# The board sleeps for an hour between pictures, and the WakeUp button moves to the next picture.
# Connection: none, the screen and the button are on the board. Power and upload over USB-C.
# Board:      Soldered Inkplate 6COLOR, running the Inkplate MicroPython firmware
# Library:    inkplate6_color, installed with mpremote mip
# Save it on the board as main.py, so it runs again after every wake-up.

import time
import machine
import esp32
from machine import Pin
from inkplate6_color import Inkplate

# Milliseconds between two pictures: one hour
SLEEP_MS = 3600 * 1000

# The places to show: the centre x and y, and how wide the screen is in the set's own numbers
VIEWS = [
    (-0.6, 0.0, 3.6),
    (-1.2026, 0.3172, 0.0517),
    (0.4133, 0.2968, 0.0619),
    (-0.4836, 0.6653, 0.1542),
    (-0.9802, 0.3199, 0.0619),
]

# How many steps a point gets before it counts as inside the set
MAX_STEPS = 100

# One computed point fills a square of 2 by 2 pixels
BLOCK = 2

inkplate = Inkplate()

# The colours of the bands outside the set, one after another
BANDS = [
    inkplate.BLUE,
    inkplate.GREEN,
    inkplate.YELLOW,
    inkplate.ORANGE,
    inkplate.RED,
    inkplate.WHITE,
]


# True for points in the two largest black shapes, the heart and the circle to its left,
# which have a formula of their own, so their points need no counting
def in_main_shapes(cx, cy):
    q = (cx - 0.25) * (cx - 0.25) + cy * cy
    in_heart = q * (q + cx - 0.25) <= 0.25 * cy * cy
    in_circle = (cx + 1) * (cx + 1) + cy * cy <= 0.0625
    return in_heart or in_circle


# Count the steps until the point runs away, or MAX_STEPS if it never does
def steps_to_escape(cx, cy):
    if in_main_shapes(cx, cy):
        return MAX_STEPS
    x = 0.0
    y = 0.0
    steps = 0
    while steps < MAX_STEPS and x * x + y * y < 4.0:
        x, y = x * x - y * y + cx, 2.0 * x * y + cy
        steps += 1
    return steps


# Compute every block of the screen and paint it in its colour
def draw_view(centre_x, centre_y, width):
    # How far one pixel moves in the set's own numbers
    pixel = width / 600
    for block_y in range(0, 448, BLOCK):
        cy = centre_y + (block_y - 224) * pixel
        for block_x in range(0, 600, BLOCK):
            cx = centre_x + (block_x - 300) * pixel
            steps = steps_to_escape(cx, cy)
            if steps == MAX_STEPS:
                colour = inkplate.BLACK
            else:
                colour = BANDS[steps % len(BANDS)]
            inkplate.fill_rect(block_x, block_y, BLOCK, BLOCK, colour)


# RTC memory keeps its content through deep sleep. It holds which view comes next.
rtc = machine.RTC()
# Anything else in it, such as numbers left by another script, means starting at view 1.
try:
    view_number = int(rtc.memory().decode())
except ValueError:
    view_number = 0
if view_number >= len(VIEWS):
    view_number = 0

inkplate.begin()

# Compute the picture, which takes a while, and show how long it took
start = time.ticks_ms()
centre_x, centre_y, width = VIEWS[view_number]
draw_view(centre_x, centre_y, width)
print(
    "View",
    view_number + 1,
    "of",
    len(VIEWS),
    "took",
    time.ticks_diff(time.ticks_ms(), start) // 1000,
    "s",
)

# A full refresh. The picture stays on the screen while the board sleeps.
inkplate.display()

# The next wake-up shows the next view
rtc.memory(str(view_number + 1).encode())

# A window to catch the board awake, so you can upload a new script
time.sleep(10)

# Wake after an hour, or when the WakeUp button on GPIO 36 goes LOW
esp32.wake_on_ext0(pin=Pin(36), level=esp32.WAKEUP_ALL_LOW)
machine.deepsleep(SLEEP_MS)
