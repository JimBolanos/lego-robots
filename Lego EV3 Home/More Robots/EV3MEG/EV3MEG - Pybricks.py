"""
EV3MEG

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) model.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: head (medium),  B and C: drive (large),
        S3: color sensor,  S4: infrared sensor
Follows a dark line on a light surface. First it asks for the two colors:
put it on each one and press the UP button. Press UP again to start.
(The original uses the center button, but in Pybricks it stops the program.)

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import ColorSensor, InfraredSensor, Motor
from pybricks.parameters import Button, Port
from pybricks.tools import wait

SPEED = -14      # how much each point of light changes the speed

ev3 = EV3Brick()
head = Motor(Port.A)
left = Motor(Port.B)
right = Motor(Port.C)
color = ColorSensor(Port.S3)
ir = InfraredSensor(Port.S4)


def wait_button(*lines):
    ev3.screen.clear()
    for i, line in enumerate(lines):
        ev3.screen.draw_text(0, 20 + 25 * i, line)
    while Button.UP not in ev3.buttons.pressed():
        wait(10)
    while ev3.buttons.pressed():
        wait(10)


def avoid_wall():
    """Say no with the head and turn around."""
    left.brake()
    right.brake()
    ev3.speaker.beep(300, 300)
    head.run(315)
    wait(1000)
    head.run(-315)
    wait(1000)
    head.hold()
    ev3.speaker.beep(400, 300)
    left.run_angle(750, 756, wait=False)
    right.run_angle(-750, 756)
    wait(1000)
    ev3.speaker.beep(800, 300)


head.run(-165)
wait(1000)
head.hold()

wait_button("Put on light color", "and press UP")
light = color.reflection()
ev3.speaker.beep(800, 200)
wait_button("Put on dark color", "and press UP")
dark = color.reflection()
ev3.speaker.beep(500, 200)
wait_button("Press UP to start")

while True:
    grey = color.reflection()
    # On the line one wheel is faster, on the floor the other one
    left.run((grey - dark) * SPEED)
    right.run((light - grey) * SPEED)
    if ir.distance() < 40:
        avoid_wall()
    wait(5)
