"""Draw a new random picture in all six colours on the Inkplate 13, then sleep for an hour.
The WakeUp button draws a new picture straight away.

Connection: none, the screen and the button are on the board. Power and upload over USB-C.
Board:      Soldered Inkplate 13, running the Inkplate MicroPython firmware
Library:    inkplate13spectra, installed with mpremote mip
Save it on the board as main.py, so it runs again after every wake-up.

Author: Borna Zelenika @ soldered.com
"""

import os
import time
import random
import machine
import esp32
from machine import Pin
from inkplate13_spectra import Inkplate

# Milliseconds between two pictures: one hour
SLEEP_MS = 3600 * 1000

# How many shapes go into one picture
SHAPES = 40

# Seed the random numbers from the ESP32's own noise, so every wake-up gives a new picture
random.seed(int.from_bytes(os.urandom(4), "little"))

inkplate = Inkplate()
inkplate.begin()
inkplate.set_rotation(1)

# Paint the whole screen in one colour, any but black (1 to 5)
background = random.randint(1, 5)
inkplate.fill_screen(background)

for i in range(SHAPES):
    # Pick one of the five colours that are not the background
    colour = random.randint(0, 4)
    if colour >= background:
        colour += 1

    # Where the shape goes and how big it is
    x = random.randint(0, 1599)
    y = random.randint(0, 1199)
    size = random.randint(40, 299)
    half = size // 2

    # 0 is a circle, 1 a square, 2 a triangle
    kind = random.randint(0, 2)
    if kind == 0:
        inkplate.fill_circle(x, y, half, colour)
    elif kind == 1:
        inkplate.fill_rect(x - half, y - half, size, size, colour)
    else:
        inkplate.fill_triangle(x, y - half, x - half, y + half, x + half, y + half, colour)

# A full refresh. The picture stays on the screen while the board sleeps.
inkplate.display()

# A window to catch the board awake, so you can upload a new script
time.sleep(10)

# Wake after an hour, or when the WakeUp button on GPIO 18 goes LOW
esp32.wake_on_ext0(pin=Pin(18), level=esp32.WAKEUP_ALL_LOW)
machine.deepsleep(SLEEP_MS)
