code.py runs on a Raspberry Pi Pico 2 (via CircuitPython). It moves an OV7670 camera along a lead-screw rail with using a stepper motor that is controller via TMC2209 stepper driver. The camera takes a snapshot every 1 mm (currently set to), which then it streams each frame to the laptop over USB. 

snapshots.py runs on the laptop. It shows the live camera and saves each snapshot, at the end it will output a side by side collage of the captured frames in the snapshots folder.
