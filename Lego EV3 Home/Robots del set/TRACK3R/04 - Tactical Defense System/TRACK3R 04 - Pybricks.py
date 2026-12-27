"""
TRACK3R 04: Tactical Defense System

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: Heavy Hammer (medium),  B and C: tracks (large),
        S4: infrared sensor
Moves around, and hits with the hammer when something is near.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import InfraredSensor, Motor
from pybricks.parameters import Port, Stop
from pybricks.tools import wait

ev3 = EV3Brick()
tool = Motor(Port.A)
left = Motor(Port.B)
right = Motor(Port.C)
ir = InfraredSensor(Port.S4)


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


tool.run_time(-300, 1000)       # hammer up
while True:
    if ir.distance() < 25:
        show("<<  <<")
        drive(-750, 750, 1000)
        show("\\   /")
        tool.run_time(1500, 300)       # hit
        for tone in (300, 250, 300, 250):          # laughs
            ev3.speaker.beep(tone, 120)
        tool.run_time(-300, 1000)
    else:
        show("O   o")
        left.run(750)
        right.run(750)
        tool.run_time(1125, 100)
        wait(100)
        show("o   O")
        left.run(750)
        right.hold()
        tool.run_time(-150, 200, then=Stop.COAST)
