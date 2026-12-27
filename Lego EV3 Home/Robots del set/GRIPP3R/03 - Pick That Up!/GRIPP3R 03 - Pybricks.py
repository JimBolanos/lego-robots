"""
GRIPP3R 03: Pick That Up!

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: gripper (medium),  B and C: drive (large),  S4: infrared sensor
Looks for a tire, takes it, and leaves it at the next thing that it finds.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import InfraredSensor, Motor
from pybricks.parameters import Port
from pybricks.tools import wait

ev3 = EV3Brick()
grip = Motor(Port.A)
left = Motor(Port.B)
right = Motor(Port.C)
ir = InfraredSensor(Port.S4)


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


def go_to_object():
    left.run(750)
    right.run(750)
    while ir.distance() >= 25:
        wait(10)
    left.hold()
    right.hold()


grip.run_time(-1125, 1000)      # open
go_to_object()
ev3.speaker.beep(300, 100)
grip.run_time(1500, 1000)       # close
drive(750, -750, 850)
go_to_object()
grip.run(-1125)                 # open
ev3.speaker.beep(800, 300)
