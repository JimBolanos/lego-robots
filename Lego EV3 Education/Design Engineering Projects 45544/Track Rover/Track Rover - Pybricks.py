"""
Track Rover

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Design Engineering robot (Core Set 45544).
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   B and C: tracks (large),  S3: color sensor
Follows the edge of a black line. On red it beeps once and on green it beeps
twice (the original says the name of the color), and it goes on.

Pybricks cannot play the recorded sounds, so short beeps replace them.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import ColorSensor, Motor
from pybricks.parameters import Color, Port
from pybricks.tools import wait

ev3 = EV3Brick()
track_b = Motor(Port.B)
track_c = Motor(Port.C)
color = ColorSensor(Port.S3)

while True:
    # Follow the line until a red or green mark
    seen = color.color()
    while seen not in (Color.RED, Color.GREEN):
        if seen == Color.WHITE:
            track_c.run(-1000)
            track_b.brake()
        else:
            track_b.run(-1000)
            track_c.brake()
        wait(5)
        seen = color.color()
    track_b.brake()
    track_c.brake()

    for i in range(1 if seen == Color.RED else 2):
        ev3.speaker.beep(800, 200)
        wait(100)
    wait(1000)

    # Leave the mark
    track_b.run(-1000)
    track_c.run(-1000)
    while color.color() not in (Color.NONE, Color.WHITE):
        wait(5)
