"""
Learning mission 4: Detect a Color

Pybricks version of the EV3-G programs of this LEGO MINDSTORMS Education EV3
Space Challenge (45570) learning mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   B and C: drive (large),  S3: color sensor
Drives until the color sensor sees the lines.
Program 4 prints the light instead of making a data log.
The project has 5 programs. Write the number of the one that you want in
PROGRAM: 0 is the main one.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import ColorSensor, Motor
from pybricks.parameters import Color, Port
from pybricks.tools import wait

PROGRAM = 0

ev3 = EV3Brick()
left = Motor(Port.B)
right = Motor(Port.C)
color = ColorSensor(Port.S3)


def drive_until(speed, *colors):
    """Drive until the sensor sees all these colors, one after another."""
    left.run(speed)
    right.run(speed)
    for wanted in colors:
        while color.color() != wanted:
            wait(5)
    left.hold()
    right.hold()


def program_0():
    drive_until(300, Color.BLACK)


def program_1():
    drive_until(300, Color.BLACK, Color.WHITE)


def program_2():
    drive_until(300, Color.BLACK, Color.WHITE, Color.BLACK)
    ev3.speaker.beep(400, 300)


def program_3():
    drive_until(250, Color.RED)


def program_4():
    left.run_angle(100, 3.3 * 360, wait=False)
    right.run_angle(100, 3.3 * 360, wait=False)
    while not right.done():
        print(color.reflection())
        wait(100)


(program_0, program_1, program_2, program_3, program_4)[PROGRAM]()
