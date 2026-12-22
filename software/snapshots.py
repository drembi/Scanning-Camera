import base64
import os
import time
import cv2
import numpy as np
import serial

W, H = 160, 120

pico = serial.Serial("/dev/ttyACM0")
pico.write(b"\x03")             # Ctrl+C: stop
time.sleep(0.5)
pico.write(b"\x02")             # Ctrl+B: exit raw REPL
time.sleep(0.5)
pico.reset_input_buffer()       # drop old output
pico.write(b"\x04")             # Ctrl+D: restart code.py
os.makedirs("snapshots", exist_ok=True)


def to_image(text):
    px = np.frombuffer(base64.b64decode(text), ">u2").reshape(H, W)   # RGB565
    r = (px >> 11) << 3
    g = ((px >> 5) & 63) << 2
    b = (px & 31) << 3
    return np.dstack([b, g, r]).astype(np.uint8)   # BGR for OpenCV


snapshots, done = [], False
while cv2.waitKey(1) != ord("q"):
    line = pico.readline().decode(errors="ignore").strip()
    if "IMG " in line:
        frame = to_image(line.split("IMG ")[1])
        cv2.imshow("Camera - press Q to quit", cv2.resize(frame, (W * 3, H * 3)))
        if not done:
            snapshots.append(frame)
            name = f"snapshots/snapshot_{len(snapshots):03d}.png"
            cv2.imwrite(name, frame)
            print("Saved", name)
    elif line.endswith("DONE"):
        done = True
        cv2.imwrite("snapshots/assembled.png", cv2.hconcat(snapshots))
        print(f"Saved snapshots/assembled.png ({len(snapshots)} snapshots side by side)")
    elif "Code done running" in line:
        raise SystemExit("The Pico stopped - see its messages above.")
    elif line:
        print("Pico:", line)