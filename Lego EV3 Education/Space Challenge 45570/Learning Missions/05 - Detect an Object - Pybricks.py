"""
Learning mission 5: Detect an Object

Pybricks version of the EV3-G programs of this LEGO MINDSTORMS Education EV3
Space Challenge (45570) learning mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: module (medium),  B and C: drive (large),
        S4: ultrasonic sensor
Stops near an object. Program 3 also takes it back.
Program 4 turns and prints the distance instead of making a data log.
The project has 5 programs. Write the number of the one that you want in
PROGRAM: 0 is the main one.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.ev3devices import Motor, UltrasonicSensor
from pybricks.parameters import Port
from pybricks.tools import wait

PROGRAM = 0

arm = Motor(Port.A)
left = Motor(Port.B)
right = Motor(Port.C)
eyes = UltrasonicSensor(Port.S4)


def drive(speed, angle):
    left.run_angle(speed, angle, wait=False)
    right.run_angle(speed, angle)


def drive_until(distance):
    """Drive until there is something this near, in mm."""
    left.run(200)
    right.run(200)
    while eyes.distance() > distance:
        wait(5)
    left.hold()
    right.hold()


def program_0():
    drive_until(120)


def program_1():
    drive_until(50)


def program_2():
    drive_until(40)


def program_3():
    left.reset_angle(0)
    drive_until(40)
    arm.run_time(-450, 1000)          # take the object
    drive(-200, left.angle())         # and go back
    arm.run_time(450, 1000)


def program_4():
    left.run_angle(100, 707, wait=False)
    right.run_angle(-100, 707, wait=False)
    while not right.done():
        print(eyes.distance())
        wait(40)


(program_0, program_1, program_2, program_3, program_4)[PROGRAM]()
