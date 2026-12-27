"""
Learning mission 2: Precise Turning

Pybricks version of the EV3-G programs of this LEGO MINDSTORMS Education EV3
Space Challenge (45570) learning mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   B and C: drive (large)
Turns exact angles, and parks in the last program.
The project has 7 programs. Write the number of the one that you want in
PROGRAM: 0 is the main one.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.ev3devices import Motor
from pybricks.parameters import Port
from pybricks.tools import wait

PROGRAM = 0

left = Motor(Port.B)
right = Motor(Port.C)


def turn(left_speed, right_speed, angle):
    """Turn both motors. The angle is the one of the faster motor."""
    fast = max(abs(left_speed), abs(right_speed))
    left.run_angle(left_speed, angle * abs(left_speed) / fast, wait=False)
    right.run_angle(right_speed, angle * abs(right_speed) / fast, wait=False)
    while not (left.done() and right.done()):
        wait(5)


def program_0():
    turn(300, -300, 707)


def program_1():
    turn(300, -300, 177)


def program_2():
    turn(-300, 300, 177)


def program_3():
    turn(300, -300, 147)


def program_4():
    turn(300, -300, 442)


def program_5():
    turn(300, -300, 29)


def program_6():
    right.run_angle(300, 560)
    wait(2000)
    turn(-420, -130, 275)
    wait(2000)
    turn(200, 310, 625)
    wait(2000)
    turn(-320, -240, 585)


(program_0, program_1, program_2, program_3, program_4,
 program_5, program_6)[PROGRAM]()
