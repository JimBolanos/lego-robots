"""
Plot Bot

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Design Engineering robot (Core Set 45544).
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   B and C: drive (large)
Draws a triangle with a pen. Change SIDES and TURN to draw other shapes.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.ev3devices import Motor
from pybricks.parameters import Port
from pybricks.tools import wait

SIDES = 3
TURN = 270        # degrees of the motors at each corner

left = Motor(Port.B)
right = Motor(Port.C)


def drive(left_speed, right_speed, angle):
    left.run_angle(left_speed, angle, wait=False)
    right.run_angle(right_speed, angle)
    wait(250)


for side in range(SIDES):
    drive(-750, -750, 360)
    drive(-1000, 1000, TURN)
