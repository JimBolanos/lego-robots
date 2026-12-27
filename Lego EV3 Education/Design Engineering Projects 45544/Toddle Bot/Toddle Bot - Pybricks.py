"""
Toddle Bot

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Design Engineering robot (Core Set 45544).
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   B and C: legs (large)
Walks 30 cm and shows the distance. Both legs must start in the position of
the building instructions.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import Motor
from pybricks.parameters import Port
from pybricks.tools import wait

ev3 = EV3Brick()
left = Motor(Port.B)
right = Motor(Port.C)

left.run_angle(-600, 9 * 360, wait=False)
right.run_angle(-600, 9 * 360)
ev3.screen.draw_text(50, 50, "30 cm")
wait(3000)
