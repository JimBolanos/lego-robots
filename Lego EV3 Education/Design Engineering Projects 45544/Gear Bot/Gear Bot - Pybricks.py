"""
Gear Bot

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Design Engineering robot (Core Set 45544).
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   B and C: drive (large)
Climbs a ramp at full power. Its gears make it slow and strong.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.ev3devices import Motor
from pybricks.parameters import Port

left = Motor(Port.B)
right = Motor(Port.C)

left.run_angle(1000, 13 * 360, wait=False)
right.run_angle(1000, 13 * 360)
