"""
BANNER PRINT3R

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) model.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: pen position (medium),  B: pen lift (large),  C: paper (large)
Before you start: put the pen up, and at the bottom of the paper.
Prints "LEGO EV3". To print other words, draw new letters in LETTERS.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import Motor
from pybricks.parameters import Port
from pybricks.tools import wait

TEXT = "LEGO EV3"

# Points of each letter: (x, y). x moves the paper (a letter is 50 wide) and
# y moves the pen (0 = bottom, 100 = top). UP lifts the pen before the next point.
UP = None
LETTERS = {
    "L": (UP, (0, 100), (0, 0), (50, 0)),
    "E": (UP, (50, 100), (0, 100), (0, 0), (50, 0), UP, (0, 50), (50, 50)),
    "G": (UP, (50, 100), (0, 100), (0, 0), (50, 0), (50, 50), (25, 50)),
    "O": (UP, (50, 100), (0, 100), (0, 0), (50, 0), (50, 100)),
    "V": (UP, (0, 100), (30, 0), (60, 100)),
    "3": (UP, (0, 100), (50, 100), (50, 0), (0, 0), UP, (0, 50), (50, 50)),
    " ": (),
}
# Where the next letter starts (60 for the others)
WIDTH = {"V": 80, " ": 50}

ev3 = EV3Brick()
pen_y = Motor(Port.A)
pen_lift = Motor(Port.B)
paper = Motor(Port.C)


def plot(x, y, pen_up):
    """Lift or lower the pen, and then move it in a straight line."""
    pen_lift.run_target(1000, 0 if pen_up else 180)
    wait(50)
    pen_y.run_target(1050, y * 2.8, wait=False)
    paper.run_target(500, x * 3.6)
    while not pen_y.done():
        wait(5)


def draw_letter(letter):
    pen_up = True
    for point in LETTERS[letter]:
        if point is UP:
            pen_up = True
        else:
            plot(point[0], point[1], pen_up)
            pen_up = False
    plot(WIDTH.get(letter, 60), 0, True)
    paper.reset_angle(0)              # the next letter starts here


for motor in (pen_y, pen_lift, paper):
    motor.reset_angle(0)
for letter in TEXT:
    ev3.screen.print(letter)
    draw_letter(letter)
plot(400, 0, True)                    # take out the paper
