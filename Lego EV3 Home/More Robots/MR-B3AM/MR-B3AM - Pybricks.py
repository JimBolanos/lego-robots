"""
MR-B3AM

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) model.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: rollers (medium),  S3: color sensor
Insert a LEGO Technic beam and it says its length and its color.
Press the UP button for the next one.
(The original uses the center button, but in Pybricks it stops the program.)
As in the original, only black and red beams have a length table: for the
other colors it shows the degrees, so that you can write your own tables.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import ColorSensor, Motor
from pybricks.parameters import Button, Color, Port, Stop
from pybricks.tools import wait

# Largest angle of the rollers for each length
SIZES = ("5L", "7L", "9L", "11L", "13L", "15L")
BLACK_TABLE = (400, 600, 800, 1000, 1300, 1500, 1700)
RED_TABLE = (400, 800, 1050, 1300, 1500, 1700, 1900)

# color, name, table
COLORS = (
    (Color.BLACK, "BLACK", BLACK_TABLE), (Color.RED, "RED", RED_TABLE),
    (Color.BLUE, "BLUE", None), (Color.GREEN, "GREEN", None),
    (Color.YELLOW, "YELLOW", None), (Color.WHITE, "WHITE", None),
    (Color.BROWN, "BROWN", None), (Color.NONE, "?", None),
)

ev3 = EV3Brick()
rollers = Motor(Port.A)
sensor = ColorSensor(Port.S3)
sensor.detectable_colors([c[0] for c in COLORS])


def show(*lines):
    ev3.screen.clear()
    ev3.screen.draw_text(20, 0, "Mr. B3am!")
    for i, line in enumerate(lines):
        ev3.screen.draw_text(0, 30 + 25 * i, line)


def beam_size(table, angle):
    if table:
        for i, size in enumerate(SIZES):
            if table[i] <= angle <= table[i + 1]:
                return size
    return str(angle) + " deg"


def process_beam():
    """Return the color and the length (in degrees of the rollers)."""
    show("Insert B3am!")
    rollers.run(-225)
    while sensor.reflection() < 3:
        wait(5)
    rollers.hold()
    ev3.speaker.beep(800, 200)

    show("Measuring B3am!")
    rollers.reset_angle(0)
    rollers.run(-225)
    while sensor.reflection() > 1:
        wait(5)
    rollers.hold()
    length = abs(rollers.angle())

    show("Detecting Color!")
    rollers.run_angle(225, length / 2)        # back to the middle of the beam
    color = sensor.color()
    ev3.speaker.beep(1000, 200)

    show("Ejecting B3am!")
    rollers.run_angle(225, length / 2 + 700, then=Stop.COAST)
    return color, length


while True:
    color, length = process_beam()
    for c, name, table in COLORS:
        if c == color:
            show("Color: " + name, "Length: " + beam_size(table, length), "Press UP...")
    while Button.UP not in ev3.buttons.pressed():
        wait(10)
