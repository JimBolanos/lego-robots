"""
Motors and Sensors 1: Motor

Pybricks version of the EV3 Classroom program of this LEGO MINDSTORMS Education
EV3 lesson (Core Set 45544).
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   D: large motor
The motor turns once.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.ev3devices import Motor
from pybricks.parameters import Port

motor = Motor(Port.D)

motor.run_angle(500, 360)
