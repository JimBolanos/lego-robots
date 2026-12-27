"""
Tank Bot

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Expansion Set (45560) model.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   B and D: drive (large),  S4: gyro sensor
Drives a shape on the floor. LEFT and RIGHT buttons choose it, UP starts.
(The original has one button for each shape, but in Pybricks the center
button stops the program.)

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import GyroSensor, Motor
from pybricks.parameters import Button, Port
from pybricks.tools import wait

SIDE = 5 * 360        # length of each side, in degrees of the motors

ev3 = EV3Brick()
left = Motor(Port.B)
right = Motor(Port.D)
gyro = GyroSensor(Port.S4)

# Points to draw each shape, and angle to turn at each corner.
# The turns are a bit short because the robot does not stop right away.
SHAPES = (
    (((68, 83), (108, 83), (88, 48), (68, 83)), 114),
    (((68, 44), (108, 44), (108, 84), (68, 84), (68, 44)), 84),
    (((68, 94), (108, 94), (120, 56), (88, 32), (56, 56), (68, 94)), 67),
    (((68, 98), (108, 98), (128, 64), (108, 30), (68, 30), (48, 64),
      (68, 98)), 55),
    (((68, 83), (68, 48), (108, 48)), None),      # go around and come back
)


def forward():
    left.run_angle(-500, SIDE, wait=False)
    right.run_angle(-500, SIDE)


def turn_to(angle):
    """Turn until the gyro sensor reaches this angle."""
    if angle > gyro.angle():
        left.run(-250)
        right.run(250)
        ev3.speaker.beep(700, 100)
        while gyro.angle() < angle:
            wait(5)
    else:
        left.run(250)
        right.run(-250)
        ev3.speaker.beep(700, 100)
        while gyro.angle() > angle:
            wait(5)


def draw(points):
    ev3.screen.clear()
    x1, y1 = points[0]
    for x2, y2 in points[1:]:
        ev3.screen.draw_line(x1, y1, x2, y2)
        x1, y1 = x2, y2


def choose(number):
    """Change the shape with LEFT and RIGHT until UP is pressed."""
    while True:
        draw(SHAPES[number][0])
        while ev3.buttons.pressed():
            wait(10)
        while not ev3.buttons.pressed():
            wait(10)
        b = ev3.buttons.pressed()
        if Button.UP in b:
            return number
        if Button.RIGHT in b:
            number = (number + 1) % len(SHAPES)
        elif Button.LEFT in b:
            number = (number - 1) % len(SHAPES)


shape = 0
while True:
    shape = choose(shape)
    wait(1000)
    points, corner = SHAPES[shape]
    if corner:
        for i in range(len(points) - 1):
            gyro.reset_angle(0)
            forward()
            turn_to(corner)
    else:
        gyro.reset_angle(0)
        for angle in (84, 257, 167, -18):
            forward()
            turn_to(angle)
    left.brake()
    right.brake()
