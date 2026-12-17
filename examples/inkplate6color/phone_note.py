# Send a note from your phone to the Inkplate 6COLOR. The board runs a small web page with a text field
# and a choice of colour, and draws every note it receives across the screen.
# Connection: none. Needs a Wi-Fi network, and a phone or computer on the same network.
# Board:      Soldered Inkplate 6COLOR, running the Inkplate MicroPython firmware
# Library:    inkplate6_color, installed with mpremote mip

import time
import socket
import network
from inkplate6_color import Inkplate
import gfx_standard_font_01

# The name and the password of your Wi-Fi network
ssid = ""
password = ""

# The page the phone opens: a text field, a choice of colour and a button.
# The numbers are the library's colour numbers.
PAGE = (
    "<!DOCTYPE html><html><head><meta charset='utf-8'>"
    "<meta name='viewport' content='width=device-width, initial-scale=1'>"
    "<title>Inkplate note</title></head><body style='font-family:sans-serif;margin:24px'>"
    "<h2>Send a note to the Inkplate</h2>"
    "<form action='/show'>"
    "<p><textarea name='text' rows='4' cols='30' maxlength='160'></textarea></p>"
    "<p><select name='colour'><option value='0'>Black</option><option value='4'>Red</option>"
    "<option value='3'>Blue</option><option value='2'>Green</option><option value='6'>Orange</option></select> "
    "<button>Send</button></p></form></body></html>"
)
DONE = (
    "<p style='font-family:sans-serif'>On its way to the screen. <a href='/'>Another note</a></p>"
)

# The note area: where it starts, how wide a line can be, and how many lines fit
NOTE_X = 30
NOTE_Y = 30
NOTE_WIDTH = 540
LINE_HEIGHT = 52
MAX_LINES = 7
NOTE_SIZE = 2

inkplate = Inkplate()
inkplate.begin()


# A form sends spaces as + and other signs as % and two hex digits. Turn them back into text.
def decode(value):
    value = value.replace("+", " ")
    out = bytearray()
    i = 0
    while i < len(value):
        if value[i] == "%" and i + 2 < len(value):
            out.append(int(value[i + 1 : i + 3], 16))
            i += 3
        else:
            out.extend(value[i].encode())
            i += 1
    return out.decode("utf-8", "ignore")


# Split "text=Hello&colour=4" into {"text": "Hello", "colour": "4"}
def read_form(query):
    form = {}
    for pair in query.split("&"):
        if "=" in pair:
            key, value = pair.split("=", 1)
            form[key] = decode(value)
    return form


# How wide a piece of text is on the screen, in pixels, at text size `size`.
# Each letter of the built-in font knows its own width. Letters it does not have print as "?".
def text_width(text, size):
    width = 0
    for letter in text:
        try:
            width += gfx_standard_font_01.get_ch(letter)[2]
        except (ValueError, TypeError):
            width += gfx_standard_font_01.get_ch("?")[2]
    return width * size


# Write text in lines no wider than NOTE_WIDTH, breaking each line between two words
def draw_wrapped(text):
    line = ""
    line_number = 0
    for word in text.split():
        # The word goes on this line if the line is still empty or the word fits
        longer = word
        if line != "":
            longer = line + " " + word
        if line == "" or text_width(longer, NOTE_SIZE) <= NOTE_WIDTH:
            line = longer
        else:
            # It does not fit: write the line, and the word starts the next one
            inkplate.print_text(NOTE_X, NOTE_Y + line_number * LINE_HEIGHT, line)
            line_number += 1
            line = word
            if line_number == MAX_LINES:
                return

    # The last line
    inkplate.print_text(NOTE_X, NOTE_Y + line_number * LINE_HEIGHT, line)


# Draw a note across the screen, with the board's address at the bottom
def draw_note(text, colour):
    inkplate.clear_display()
    inkplate.set_text_color(colour)
    inkplate.set_text_size(NOTE_SIZE)
    draw_wrapped(text)

    inkplate.set_text_color(inkplate.BLACK)
    inkplate.set_text_size(1)
    inkplate.print_text(30, 412, "Send a note: http://" + address)
    inkplate.display()


# Join the Wi-Fi network
station = network.WLAN(network.STA_IF)
station.active(True)
station.connect(ssid, password)
while not station.isconnected():
    time.sleep(0.5)
address = station.ifconfig()[0]
print("Open http://" + address)

# Listen on port 80, the one a browser uses when the address has no port in it
server = socket.socket()
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind(("0.0.0.0", 80))
server.listen(1)

# The first screen says where to send a note
draw_note("Send me a note from your phone.", inkplate.BLUE)

# Answer whoever is asking, over and over
while True:
    client, _ = server.accept()
    request = client.recv(1024).decode("utf-8", "ignore")
    # The first line is like "GET /show?text=Hello&colour=4 HTTP/1.1"
    parts = request.split(" ")
    path = parts[1] if len(parts) > 1 else "/"

    if path.startswith("/show?"):
        # Answer first, then draw, because a refresh takes half a minute
        form = read_form(path[6:])
        client.send(
            "HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nConnection: close\r\n\r\n" + DONE
        )
        client.close()
        text = form.get("text", "")
        colour = int(form.get("colour", "0"))
        print("Note in colour {}: {}".format(colour, text))
        draw_note(text, colour)
    else:
        client.send(
            "HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nConnection: close\r\n\r\n" + PAGE
        )
        client.close()
