"""
SPIK3R 03: Crush It!

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: claw (medium),  B: legs (large)
Opens and closes the claw, and walks.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import Motor
from pybricks.parameters import Port

ev3 = EV3Brick()
claw = Motor(Port.A)
legs = Motor(Port.B)


def snap(times):
    for i in range(times):
        claw.run_time(1125, 200)
        claw.run_time(-1125, 200)


claw.run_time(750, 1000)
claw.run_time(-750, 300)
for i in range(2):
    snap(3)
    legs.run_angle(1000, 1080)
    ev3.speaker.beep(1000, 100)
    legs.run_angle(-1000, 720)
    ev3.speaker.beep(1400, 100)
    legs.run(250)
    ev3.speaker.beep(800, 100)
