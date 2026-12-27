"""
Learning mission 9: Calibrate Color Sensor

Pybricks version of the EV3-G programs of this LEGO MINDSTORMS Education EV3
Space Challenge (45570) learning mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   B and C: drive (large),  S3: color sensor
Drives to the line. Programs 1 and 2 calibrate the sensor first: put it over
black and press DOWN, over white and press UP, then press RIGHT to start.
(The original starts with the center button, but in Pybricks that button
stops the program.)
The project has 3 programs. Write the number of the one that you want in
PROGRAM: 0 is the main one.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import ColorSensor, Motor
from pybricks.parameters import Button, Port
from pybricks.tools import StopWatch, wait

PROGRAM = 0

ev3 = EV3Brick()
left = Motor(Port.B)
right = Motor(Port.C)
color = ColorSensor(Port.S3)
black, white = 0, 100


def light():
    """Reflected light: 0 is black, 100 is white."""
    if white == black:
        return 0
    return (color.reflection() - black) * 100 / (white - black)


def show_light():
    ev3.screen.clear()
    ev3.screen.draw_text(60, 50, str(color.reflection()))
    wait(50)


def wait_button(button):
    while button not in ev3.buttons.pressed():
        show_light()
    while button in ev3.buttons.pressed():
        show_light()


def calibrate():
    global black, white
    wait_button(Button.DOWN)
    black = color.reflection()
    ev3.speaker.beep(1000, 100)
    wait_button(Button.UP)
    white = color.reflection()
    ev3.speaker.beep(1000, 100)
    wait_button(Button.RIGHT)


def drive_to_line():
    left.run(200)
    right.run(200)
    while light() > 40:
        wait(5)
    left.hold()
    right.hold()


def program_0():
    drive_to_line()


def program_1():
    calibrate()
    drive_to_line()
    ev3.speaker.beep(1000, 100)
    while True:
        show_light()


def program_2():
    # Follow the line for 10 seconds
    calibrate()
    clock = StopWatch()
    while clock.time() < 10000:
        if light() < 50:
            right.hold()
            left.run(300)
        else:
            left.hold()
            right.run(300)
        wait(5)
    left.hold()
    right.hold()
    ev3.speaker.beep(1000, 100)


(program_0, program_1, program_2)[PROGRAM]()
