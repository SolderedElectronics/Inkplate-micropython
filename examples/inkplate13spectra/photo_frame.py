"""Show the JPG pictures on the microSD card one after another, a new one every three hours.
The WakeUp button skips to the next picture.

Connection: a microSD card with JPG pictures, 1600 x 1200 pixels or smaller. Power and upload over USB-C.
Board:      Soldered Inkplate 13, running the Inkplate MicroPython firmware
Library:    inkplate13spectra, installed with mpremote mip
Save it on the board as main.py, so it runs again after every wake-up.

Author: Borna Zelenika @ soldered.com
"""

import os
import time
import machine
import esp32
from machine import Pin
from inkplate13_spectra import Inkplate

# Milliseconds between two pictures: three hours
SLEEP_MS = 3 * 3600 * 1000

# RTC memory keeps its content through deep sleep. It holds which picture comes next.
rtc = machine.RTC()
saved = rtc.memory()
if saved:
    picture_number = int(saved.decode())
else:
    picture_number = 0

inkplate = Inkplate()
inkplate.begin()
inkplate.set_rotation(1)
inkplate.set_text_color(inkplate.BLACK)
inkplate.set_text_size(2)

inkplate.init_sd_card()
if "sd" not in os.listdir("/"):
    inkplate.print_text(50, 80, "SD card error!")
else:
    # Every file on the card whose name ends in .jpg or .JPG, in the order the card keeps them
    pictures = [name for name in os.listdir("/sd") if name.lower().endswith(".jpg")]

    if not pictures:
        inkplate.print_text(50, 80, "No JPG pictures on the card")
    else:
        # If the number has run past the last picture, start again from the first
        if picture_number >= len(pictures):
            picture_number = 0

        # Draw the picture with dithering, then move on to the next one for the next wake-up
        path = "/sd/" + pictures[picture_number]
        try:
            inkplate.draw_image(path, 0, 0, dither=True)
        except ValueError:
            # This firmware cannot dither a picture as wide as the screen, so draw it without dithering
            inkplate.draw_image(path, 0, 0, dither=False)
        except OSError:
            inkplate.print_text(50, 80, "Could not open the picture")
        picture_number += 1

rtc.memory(str(picture_number).encode())

inkplate.display()
inkplate.sd_card_sleep()

# A window to catch the board awake, so you can upload a new script
time.sleep(10)

# Wake after three hours, or when the WakeUp button on GPIO 18 goes LOW
esp32.wake_on_ext0(pin=Pin(18), level=esp32.WAKEUP_ALL_LOW)
machine.deepsleep(SLEEP_MS)
