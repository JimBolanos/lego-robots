"""
Free the MSL Robot

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Space Challenge (45570) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: collector module (medium),  B and C: drive (large)
Goes up to the crater, catches the MSL robot and pulls it out.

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


left.run_angle(300, 65)
drive(300, 5.4 * 360)

# Catch it and pull it out
module.run_angle(-150, 100)
drive(-300, 3.4 * 360)

# Free it and go back
module.run_angle(450, 20)
drive(300, 100)
module.run_angle(150, 100)
drive(-300, 2 * 360)
left.run_angle(-300, 60)
