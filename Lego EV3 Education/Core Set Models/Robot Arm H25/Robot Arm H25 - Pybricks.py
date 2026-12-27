"""
Robot Arm H25

Pybricks version of the EV3 Classroom program of this LEGO MINDSTORMS Education
EV3 robot (Core Set 45544).
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: gripper (medium),  B: elbow (large),  C: base (large),
        S1: touch sensor,  S3: color sensor
Press UP or DOWN to choose a side, then RIGHT. The arm takes the object of
that side to the center. (The original uses the center button, but in Pybricks
that button stops the program.)

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import ColorSensor, Motor, TouchSensor
from pybricks.parameters import Button, Color, Port
from pybricks.tools import wait

ev3 = EV3Brick()
gripper = Motor(Port.A)
elbow = Motor(Port.B)
base = Motor(Port.C)
touch = TouchSensor(Port.S1)
sensor = ColorSensor(Port.S3)

UP_SIDE = 0.865 * 360
DOWN_SIDE = -0.85 * 360


def raise_arm():
    """Go up until the color sensor sees the arm."""
    elbow.run(-500)
    while sensor.reflection() <= 25:
        wait(5)
    elbow.brake()


def lower_arm():
    elbow.run_angle(200, 275)


def open_gripper():
    gripper.run_angle(-750, 90)


def close_gripper():
    gripper.run_time(450, 1000)


def turn_base(speed, angle):
    base.run_angle(speed, angle)


def show(text):
    ev3.screen.clear()
    ev3.screen.draw_text(60, 50, text)


def choose():
    """Wait for UP or DOWN and return the angle of that side."""
    while True:
        pressed = ev3.buttons.pressed()
        if Button.UP in pressed:
            return UP_SIDE
        if Button.DOWN in pressed:
            return DOWN_SIDE
        wait(10)


# Starting position
raise_arm()
close_gripper()
open_gripper()
base.run(500)
while not touch.pressed():
    wait(5)
turn_base(-500, 0.86 * 360)

while True:
    show("?")
    ev3.light.on(Color.ORANGE)
    side = choose()
    ev3.light.off()
    ev3.speaker.beep(300, 200)
    show("OK")
    while Button.RIGHT not in ev3.buttons.pressed():
        wait(10)

    # Go to the object and take it
    show("Go")
    turn_base(650, side)
    lower_arm()
    close_gripper()
    raise_arm()

    # Leave it in the center
    turn_base(650, -side)
    lower_arm()
    open_gripper()
    raise_arm()
