"""
TRACK3R 02: Blast It Away

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: Blasting Bazooka (medium),  B and C: tracks (large)
Turns to one side and shoots 1 ball, then to the other side and shoots 2.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import Motor
from pybricks.parameters import Port
from pybricks.tools import wait

ev3 = EV3Brick()
tool = Motor(Port.A)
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


show("<<  <<")
drive(-250, 250, 50)
tool.run_angle(1500, 1080)      # 1 ball
show(">>  >>")
drive(250, -250, 100)
tool.run_angle(1500, 2160)      # 2 balls
show(">   <")
drive(-250, 250, 50)
for tone in (500, 400, 500, 400):      # laughs
    ev3.speaker.beep(tone, 100)
