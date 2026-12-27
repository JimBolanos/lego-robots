"""
EV3RSTORM 01: Driving and Turning

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   B and C: legs (large)
Drives forward and turns to one side, then forward and to the other side.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import Motor
from pybricks.parameters import Port
from pybricks.tools import wait

ev3 = EV3Brick()
left = Motor(Port.B)
right = Motor(Port.C)


def show(text):
    ev3.screen.clear()
    ev3.screen.draw_text(40, 50, text)



def drive(left_speed, right_speed, degrees):
    # The faster wheel turns the given degrees.
    top = max(abs(left_speed), abs(right_speed))
    if left_speed:
        left.run_angle(left_speed, degrees * abs(left_speed) / top, wait=(right_speed == 0))
    else:
        left.hold()
    if right_speed:
        right.run_angle(right_speed, degrees * abs(right_speed) / top)
    else:
        right.hold()


show("O   O")
drive(750, 750, 1800)
show("O_  O_")
drive(750, 0, 1800)
show("O   O")
drive(750, 750, 1800)
show("_O  _O")
drive(0, 750, 1800)
