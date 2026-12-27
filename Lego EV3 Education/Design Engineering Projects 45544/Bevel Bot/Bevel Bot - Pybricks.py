"""
Bevel Bot

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Design Engineering robot (Core Set 45544).
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: drive (medium)
Drives 100 cm and shows the distance.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import Motor
from pybricks.parameters import Port
from pybricks.tools import wait

ev3 = EV3Brick()
drive = Motor(Port.A)

drive.run_angle(-1500, 17.7 * 360)
ev3.screen.draw_text(50, 50, "100 cm")
wait(3000)
