"""
Launch the Satellite

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Space Challenge (45570) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: satellite module (medium),  B and C: drive (large)
Takes the satellite to its orbit, leaves it there and goes back.
Start with the satellite on the module.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.ev3devices import Motor
from pybricks.parameters import Port

module = Motor(Port.A)
left = Motor(Port.B)
right = Motor(Port.C)


def drive(speed, angle):
    left.run_angle(speed, angle, wait=False)
    right.run_angle(speed, angle)


right.run_angle(300, 87)
drive(300, 1200)
module.run_angle(-150, 80)
drive(-300, 1160)
module.run_angle(300, 80)
