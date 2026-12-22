import time
import board
import bitbangio
import digitalio
import binascii
from adafruit_ov7670 import OV7670, OV7670_SIZE_DIV4, OV7670_COLOR_RGB

TRAVEL_MM = 100
MM_PER_FRAME = 1
MM_PER_TURN = 8     # T8 lead screw
FRAMES = round(TRAVEL_MM / MM_PER_FRAME)
STEPS = round(MM_PER_FRAME * 1600 / MM_PER_TURN)   # 1600 microsteps/turn
HOLD = True         # keep motor locked after scan

STEP = digitalio.DigitalInOut(board.GP8)     # pin 11
DIR = digitalio.DigitalInOut(board.GP6)      # pin 9
EN = digitalio.DigitalInOut(board.GP7)       # pin 10
for pin in (STEP, DIR, EN):
    pin.switch_to_output(False)  # EN low = motor on


def turn(steps):
    DIR.value = steps < 0          # reversed
    for _ in range(abs(steps)):
        STEP.value = True
        time.sleep(0.001)
        STEP.value = False
        time.sleep(0.001)


with digitalio.DigitalInOut(board.GP11) as reset:   # reset camera
    reset.switch_to_output(False)                   # to free I2C lines
    time.sleep(0.001)
    i2c = bitbangio.I2C(board.GP26, board.GP22)     # SCL pin 31, SDA pin 29

cam = OV7670(
    i2c,
    data_pins=[board.GP14, board.GP15, board.GP16, board.GP17,    # D0-D3: pins 19-22
               board.GP18, board.GP19, board.GP20, board.GP21],   # D4-D7: pins 24-27
    clock=board.GP12,    # PCLK  pin 16
    vsync=board.GP9,     # VSYNC pin 12
    href=board.GP13,     # HREF  pin 17
    mclk=board.GP10,     # XCLK  pin 14
    reset=board.GP11,    # RESET pin 15
)
cam.size = OV7670_SIZE_DIV4        # 160 x 120
cam.colorspace = OV7670_COLOR_RGB  # RGB565
buf = bytearray(160 * 120 * 2)


def send_frame():
    cam.capture(buf)
    print("IMG", binascii.b2a_base64(buf).decode(), end="")


time.sleep(1)                      # camera warm-up

for _ in range(FRAMES):
    send_frame()
    turn(STEPS)
    time.sleep(0.5)                # settle
EN.value = not HOLD
print("DONE")

# live stream
while True:
    send_frame()