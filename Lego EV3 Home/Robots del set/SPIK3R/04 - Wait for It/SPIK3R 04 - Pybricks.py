"""
SPIK3R 04: Wait for It

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: claw (medium),  B: legs (large),  D: tail (large),
        S4: infrared sensor
Turns until it finds something near, and then attacks. It does it 3 times.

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


def snap(times):
    for i in range(times):
        claw.run_time(1125, 200)
        claw.run_time(-1125, 200)


claw.run_time(750, 1000)
claw.run_time(-750, 300)
tail.run_time(400, 1000)
for i in range(3):
    legs.run(-750)                  # turn and look for something
    ev3.speaker.beep(1000, 100)
    while ir.distance() >= 40:
        wait(10)
    legs.run(250)
    ev3.speaker.beep(1400, 100)
    tail.run_angle(-750, 220)
    ev3.speaker.beep(1200, 100)
    tail.run_time(-1000, 1000)      # shoot
    ev3.speaker.beep(800, 100)
    snap(1)
    legs.run_angle(-750, 720)
    tail.run_time(400, 1000)
    legs.run_angle(750, 720)
