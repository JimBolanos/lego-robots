"""
Learning mission 8: Intelligent Movements

Pybricks version of the EV3-G programs of this LEGO MINDSTORMS Education EV3
Space Challenge (45570) learning mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: module (medium),  B and C: drive (large),
        S4: ultrasonic sensor
Drives, remembers how far it went and comes back. Program 2 also brings the
object.
The project has 3 programs. Write the number of the one that you want in
PROGRAM: 0 is the main one.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.ev3devices import Motor, UltrasonicSensor
from pybricks.parameters import Port
from pybricks.tools import wait
from urandom import randint

PROGRAM = 0

arm = Motor(Port.A)
left = Motor(Port.B)
right = Motor(Port.C)
eyes = UltrasonicSensor(Port.S4)
left.reset_angle(0)


def drive(speed, angle):
    left.run_angle(speed, angle, wait=False)
    right.run_angle(speed, angle)


def drive_until(distance):
    """Drive until there is something this near, in mm."""
    left.run(300)
    right.run(300)
    while eyes.distance() > distance:
        wait(5)
    left.hold()
    right.hold()


def go_back():
    drive(-300, left.angle())


def program_0():
    drive(300, randint(1, 3) * 360)
    wait(1000)
    go_back()


def program_1():
    drive_until(40)
    wait(1000)
    go_back()


def program_2():
    drive_until(40)
    arm.run_time(-450, 1000)
    go_back()
    arm.run_time(450, 1000)


(program_0, program_1, program_2)[PROGRAM]()
