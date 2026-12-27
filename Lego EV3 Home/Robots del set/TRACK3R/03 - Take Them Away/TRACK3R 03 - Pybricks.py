"""
TRACK3R 03: Take Them Away

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: Gripping Claw (medium),  B and C: tracks (large)
Takes 2 tires, one after the other, and leaves them in another place.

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


tool.run(-1125)                 # open
for i in range(2):
    drive(750, 750, 720)
    tool.run(1125)              # close
    ev3.speaker.beep(300, 200)
    wait(500)
    drive(750, 225, 1080)
    tool.run(-1125)             # open
    ev3.speaker.beep(800, 200)
    wait(500)
    drive(-750, -225, 1080)
drive(-750, -750, 1440)
for tone in (500, 600, 800, 1000):
    ev3.speaker.beep(tone, 150)
