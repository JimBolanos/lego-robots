"""
Speed Bot

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Design Engineering robot (Core Set 45544).
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   B and C: drive (large)
Drives a random distance and shows its average speed.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import Motor
from pybricks.parameters import Port
from pybricks.tools import StopWatch, wait
from urandom import randint

WHEEL = 5.6        # diameter of the wheels in cm

ev3 = EV3Brick()
left = Motor(Port.B)
right = Motor(Port.C)

angle = randint(3 * 360, 6 * 360)
right.reset_angle(0)
timer = StopWatch()
left.run_angle(1000, angle, wait=False)
right.run_angle(1000, angle)

seconds = timer.time() / 1000
distance = right.angle() / 360 * WHEEL * 3.14
ev3.screen.draw_text(40, 50, str(round(distance / seconds)) + " cm/s")
wait(2000)
