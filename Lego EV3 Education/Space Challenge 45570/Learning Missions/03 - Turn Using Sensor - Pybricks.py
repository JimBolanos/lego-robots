"""
Learning mission 3: Turn Using Sensor

Pybricks version of the EV3-G programs of this LEGO MINDSTORMS Education EV3
Space Challenge (45570) learning mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   B and C: drive (large),  S2: gyro sensor
Turns with the gyro sensor. The last program drives a square.
The project has 5 programs. Write the number of the one that you want in
PROGRAM: 0 is the main one.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.ev3devices import GyroSensor, Motor
from pybricks.parameters import Port
from pybricks.tools import wait

PROGRAM = 0

left = Motor(Port.B)
right = Motor(Port.C)
gyro = GyroSensor(Port.S2)
gyro.reset_angle(0)


def drive(speed, angle):
    left.run_angle(speed, angle, wait=False)
    right.run_angle(speed, angle)


def turn_to(angle):
    """Turn until the gyro sensor reaches this angle."""
    if angle > gyro.angle():
        left.run(100)
        right.run(-100)
        while gyro.angle() < angle:
            wait(5)
    else:
        left.run(-100)
        right.run(100)
        while gyro.angle() > angle:
            wait(5)
    left.hold()
    right.hold()


def program_0():
    turn_to(90)


def program_1():
    turn_to(45)


def program_2():
    turn_to(180)


def program_3():
    turn_to(360)
    wait(2000)
    turn_to(0)


def program_4():
    for i in range(4):
        drive(300, 682)
        wait(1000)
        turn_to(gyro.angle() + 85)     # it does not stop right away
        wait(1000)


(program_0, program_1, program_2, program_3, program_4)[PROGRAM]()
