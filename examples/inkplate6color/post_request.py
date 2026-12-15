# Send the battery voltage of the Inkplate 6COLOR to a test server in a POST request, and show the answer.
# Connection: none. Needs a Wi-Fi network.
# Board:      Soldered Inkplate 6COLOR, running the Inkplate MicroPython firmware
# Library:    inkplate6_color, installed with mpremote mip

# Pull in the modules for the pauses, the Wi-Fi and web requests, and the Inkplate library
import time
import network
import requests
from inkplate6_color import Inkplate

# The name and the password of your Wi-Fi network
ssid = ""
password = ""

# The test server. It accepts what you send and answers as if it had saved it, but it keeps nothing.
SERVER_URL = "https://jsonplaceholder.typicode.com/posts"

# The object that stands for the screen
inkplate = Inkplate()


# Stop with a message on the screen
def fail(message):
    inkplate.print_text(20, 20, message)
    inkplate.display()
    raise SystemExit


# Start the display. begin() leaves the frame buffer empty and white.
inkplate.begin()
inkplate.set_text_color(inkplate.BLACK)
inkplate.set_text_size(1)

# Join the Wi-Fi network
station = network.WLAN(network.STA_IF)
station.active(True)
station.connect(ssid, password)
while not station.isconnected():
    time.sleep(0.5)

# Read the battery voltage, as in T11, and turn it into text with two decimals
voltage_text = "{:.2f}".format(inkplate.read_battery())

# Build the message to send: a dictionary with two names and their values
message = {"title": "Inkplate battery", "body": voltage_text + " V"}

# Send it with a POST request. json=message turns the dictionary into JSON text and tells the
# server that the body is JSON. If the request never reaches the server, say so.
try:
    response = requests.post(SERVER_URL, json=message)
except OSError:
    fail("Could not reach the server")

# Read the answer: the server sends back what it received, and adds an id of its own
status = response.status_code
answer = response.json()
response.close()
server_id = answer["id"]

# Draw the result: one line for each value, all in the same size
inkplate.set_text_size(2)
inkplate.set_text_color(inkplate.BLUE)
inkplate.print_text(60, 56, "POST request")
inkplate.set_text_color(inkplate.BLACK)
inkplate.print_text(60, 156, "Sent: " + voltage_text + " V")
inkplate.print_text(60, 236, "Status: " + str(status))
inkplate.print_text(60, 316, "Server id: " + str(server_id))

# Send the frame buffer to the screen
inkplate.display()
