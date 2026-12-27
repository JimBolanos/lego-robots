"""
Learning mission 6: Follow a Line

Pybricks version of the EV3-G programs of this LEGO MINDSTORMS Education EV3
Space Challenge (45570) learning mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   B and C: drive (large),  S3: color sensor,
        S4: ultrasonic sensor
Follows the edge of a black line. Program 1 is very fast, program 2 stops
after 10 seconds, program 3 after 10 turns, and program 4 near an object.
The project has 5 programs. Write the number of the one that you want in
PROGRAM: 0 is the main one.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.ev3devices import (ColorSensor, Motor,
                                 UltrasonicSensor)
from pybricks.parameters import Port
from pybricks.tools import StopWatch, wait

PROGRAM = 0

left = Motor(Port.B)
right = Motor(Port.C)
color = ColorSensor(Port.S3)
eyes = UltrasonicSensor(Port.S4)

EDGE = 45


def follow(speed, near=False):
    """One turn to each side. Returns False if there is something near."""
    for motor, dark in ((right, True), (left, False)):
        motor.run(speed)
        while (color.reflection() < EDGE) != dark:
            if near and eyes.distance() <= 50:
                return False
            wait(2)
        motor.hold()
    return True


def stop():
    left.hold()
    right.hold()


def program_0():
    while True:
        follow(300)


def program_1():
    while True:
        follow(1000)


def program_2():
    clock = StopWatch()
    while clock.time() < 10000:
        follow(300)
    stop()


def program_3():
    for i in range(10):
        follow(300)
    stop()


def program_4():
    while follow(300, near=True) and eyes.distance() > 50:
        pass
    stop()


(program_0, program_1, program_2, program_3, program_4)[PROGRAM]()
