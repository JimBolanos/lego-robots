"""
Learning mission 1: Controlled Movements

Pybricks version of the EV3-G programs of this LEGO MINDSTORMS Education EV3
Space Challenge (45570) learning mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   B and C: drive (large)
Drives exact distances.
The project has 5 programs. Write the number of the one that you want in
PROGRAM: 0 is the main one.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.ev3devices import Motor
from pybricks.parameters import Port
from pybricks.tools import wait

PROGRAM = 0

left = Motor(Port.B)
right = Motor(Port.C)


def drive(speed, angle):
    left.run_angle(speed, angle, wait=False)
    right.run_angle(speed, angle)


def program_0():
    drive(300, 2 * 360)
    wait(2000)
    drive(-300, 720)


def program_1():
    drive(300, 1028)
    wait(2000)
    drive(-300, 205)
    wait(2000)
    drive(300, 616)


def program_2():
    drive(300, 513)


def program_3():
    drive(300, 1028)


def program_4():
    drive(300, 21)


(program_0, program_1, program_2, program_3, program_4)[PROGRAM]()
