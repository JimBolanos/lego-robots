"""
SPIK3R 05: Catch That Bug

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: claw (medium),  B: legs (large),  D: tail (large),
        S4: infrared sensor
Remote  channel 1, in beacon mode: this is the bug
Turns to the beacon, shoots 3 times and goes to catch it.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import InfraredSensor, Motor
from pybricks.parameters import Port
from pybricks.tools import wait

ev3 = EV3Brick()
claw = Motor(Port.A)
legs = Motor(Port.B)
tail = Motor(Port.D)
ir = InfraredSensor(Port.S4)


def beacon():
    # EV3-G measures the heading from -25 to 25, and Pybricks from -75 to 75.
    distance, angle = ir.beacon(1)
    if distance is None:
        return 100, 0
    return distance, angle / 3


def snap(times):
    for i in range(times):
        claw.run_time(1125, 200)
        claw.run_time(-1125, 200)


claw.run_time(750, 1000)
claw.run_time(-750, 300)
tail.run_time(400, 1000)
legs.run(-500)                      # turn and look for the beacon
ev3.speaker.beep(1000, 100)
while beacon()[0] >= 30:
    wait(10)
while beacon()[1] <= 5:
    wait(10)
legs.run(-200)                      # slower, to aim
while beacon()[1] >= 3:
    wait(10)
legs.hold()
ev3.speaker.beep(1400, 100)
for i in range(3):
    legs.run_angle(-750, 10)
    tail.run_angle(-750, 220)
    wait(100)
    tail.run_time(-1000, 1000)      # shoot
    tail.run_time(400, 1000)
legs.run(750)                       # go to it
ev3.speaker.beep(800, 100)
snap(5)
ev3.speaker.beep(1200, 100)
legs.run_angle(-750, 720)
legs.run_angle(750, 720)
