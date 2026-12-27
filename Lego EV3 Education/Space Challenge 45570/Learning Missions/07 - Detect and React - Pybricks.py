"""
Learning mission 7: Detect and React

Pybricks version of the EV3-G programs of this LEGO MINDSTORMS Education EV3
Space Challenge (45570) learning mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   B and C: drive (large),  S3: color sensor
Writes the color that it sees. In the main program, press UP each time.
(The original uses the center button, but in Pybricks that button stops the
program.)
The project has 3 programs. Write the number of the one that you want in
PROGRAM: 0 is the main one.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import ColorSensor, Motor
from pybricks.parameters import Button, Color, Port
from pybricks.tools import wait

PROGRAM = 0

ev3 = EV3Brick()
left = Motor(Port.B)
right = Motor(Port.C)
color = ColorSensor(Port.S3)

NAMES = {
    Color.BLACK: ("Black", 200),
    Color.BLUE: ("Blue", 300),
    Color.GREEN: ("Green", 400),
    Color.YELLOW: ("Yellow", 500),
    Color.RED: ("Red", 600),
    Color.BROWN: ("Brown", 700),
}
WHITE = ("White", 1000)


def drive(speed, angle):
    left.run_angle(speed, angle, wait=False)
    right.run_angle(speed, angle)


def say(names):
    """Write the color and make its beep."""
    name, tone = names.get(color.color(), WHITE)
    ev3.screen.clear()
    ev3.screen.draw_text(50, 40, name)
    ev3.speaker.beep(tone, 300)


def program_0():
    few = {c: NAMES[c] for c in (Color.BLACK, Color.GREEN)}
    while True:
        while Button.UP not in ev3.buttons.pressed():
            wait(10)
        while Button.UP in ev3.buttons.pressed():
            wait(10)
        say(few)


def program_1():
    for i in range(7):
        drive(300, 150)
        wait(1000)
        say(NAMES)
        wait(1000)


def program_2():
    for i in range(7):
        drive(300, 150)
        wait(1000)
        say(NAMES)
        ev3.screen.draw_text(50, 80, str(color.reflection()))
        wait(3000)


(program_0, program_1, program_2)[PROGRAM]()
