"""
Return the Rock Samples

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Space Challenge (45570) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: collector module (medium),  B and C: drive (large)
Goes around Mars, catches the rock samples and brings them to the base.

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


# Go to Mars and lift the collector
right.run_angle(300, 346)
drive(300, 870)
right.run_angle(300, 200)
module.run_time(300, 1000)

# Go around the rocks
drive(300, 612)
right.run_angle(300, 180)
drive(300, 330)
right.run_angle(300, 205)
drive(300, 390)
left.run_angle(300, 390)

# Catch them and go back
module.run_angle(-150, 190)
drive(-300, 4 * 360)
module.run_angle(300, 100)
