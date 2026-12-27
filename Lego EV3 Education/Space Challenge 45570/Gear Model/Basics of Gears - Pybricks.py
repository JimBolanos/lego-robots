"""
Basics of Gears

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Space Challenge (45570) model.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   B and C: large motors
Turns both motors once, slowly, to see how the gears move.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.ev3devices import Motor
from pybricks.parameters import Port

motor_b = Motor(Port.B)
motor_c = Motor(Port.C)

motor_b.run_angle(150, 360, wait=False)
motor_c.run_angle(150, 360)
