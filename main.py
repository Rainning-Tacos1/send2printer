from escpos.printer import Usb, Network
from dotenv import load_dotenv
import filetype
import os
from PIL import Image
import sys

load_dotenv()  # loads variables from .env into environment
CONN = os.getenv("CONN")
PIXEL_WIDTH = os.getenv("PIXEL_WIDTH")

# USB vars
USB_VID = os.getenv("USB_VID")
USB_PID = os.getenv("USB_PID")

# NET vars
NET_IP = os.getenv("NET_IP")
NET_PORT = os.getenv("NET_PORT")

def _exit(msg):
    print(msg, file=sys.stderr)
    quit()

# Check settings
conn_options = ["USB", "NETWORK"]
if CONN.upper() not in conn_options:
    _exit("Printer connection mode not set")

printer = None

conn = CONN.upper()
if conn == "USB":
    # Check all USB vars
    if (not USB_PID) or (not USB_VID):
        _exit("USB variables are not set")
    printer = Usb(int(USB_VID, 0), int(USB_PID, 0))

elif conn == "NETWORK":
    # Check all NETWORK vars
    if (not NET_IP) or (not NET_PORT):
        _exit("NETWORK variables are not set")
    printer = Network(NET_IP, NET_PORT)

else:
    _exit("Unknown connection mode")

# Check files
for arg in sys.argv[1::]:
    if (not os.path.isfile(arg)) and (not os.path.exists(arg)):
        _exit(f"File: `{arg}` does not exist or is not a file")
    print(arg)
    # Check the file type
    ftype = filetype.guess(arg)
    if ftype:
        if not f".{ftype.extension.lower()}" in Image.registered_extensions():
            _exit("extention is not supported by PIL")
        
        # print the image
        img = Image.open(arg)

        w_percent = int(PIXEL_WIDTH) / float(img.width)
        h_size = int((float(img.height) * float(w_percent)))

        img_resized = img.resize((int(PIXEL_WIDTH), h_size), Image.LANCZOS)

        printer.cut()
        printer.image(img_resized)
        printer.cut()
    else:
        # Can be a text document
        printer.cut()
        with open(arg, "r") as f:
            printer.text(f.read())
        printer.cut()
