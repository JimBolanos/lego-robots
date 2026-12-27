"""
Flower

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Design Engineering robot (Core Set 45544).
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: petals (medium),  S1: touch sensor,  S3: color sensor
The flower opens with a strong light. If you touch it, it closes and opens
again. When it gets dark it closes slowly.
Start with the flower closed. Change LIGHT if your room is darker.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.ev3devices import ColorSensor, Motor, TouchSensor
from pybricks.parameters import Port
from pybricks.tools import wait

LIGHT = 67

petals = Motor(Port.A)
touch = TouchSensor(Port.S1)
color = ColorSensor(Port.S3)

while color.ambient() <= LIGHT:
    wait(10)
petals.run_angle(-150, 120)
wait(250)

# Wait until the touch sensor is pressed and released
while not touch.pressed():
    wait(10)
while touch.pressed():
    wait(10)
petals.run_angle(750, 130)
wait(1000)
petals.run_angle(-150, 120)

while color.ambient() > LIGHT:
    wait(10)
petals.run_angle(75, 130)
