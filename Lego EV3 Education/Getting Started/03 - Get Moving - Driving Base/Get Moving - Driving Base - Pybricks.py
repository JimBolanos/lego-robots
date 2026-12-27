"""
Get Moving: Driving Base

Pybricks version of the EV3 Classroom program of this LEGO MINDSTORMS Education
EV3 lesson (Core Set 45544).
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   B and C: drive (large)
Drives forward, back and forward again.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.ev3devices import Motor
from pybricks.parameters import Port
from pybricks.tools import wait

left = Motor(Port.B)
right = Motor(Port.C)


def drive(speed, angle):
    left.run_angle(speed, angle, wait=False)
    right.run_angle(speed, angle)


drive(500, 2 * 360)       # 2 rotations
wait(1000)
drive(-500, 720)          # 720 degrees back
wait(1000)
left.run_time(500, 1000, wait=False)
right.run_time(500, 1000)
