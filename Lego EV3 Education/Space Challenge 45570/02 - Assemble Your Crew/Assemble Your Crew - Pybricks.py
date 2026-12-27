"""
Assemble Your Crew

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Space Challenge (45570) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: crew module (medium),  B and C: drive (large),  S1: color sensor
Finds the flight commander, lifts her and brings her to the base. The color
sensor tells the robot on which side she is.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.ev3devices import ColorSensor, Motor
from pybricks.parameters import Color, Port
from pybricks.tools import wait

module = Motor(Port.A)
left = Motor(Port.B)
right = Motor(Port.C)
color = ColorSensor(Port.S1)
black, white = 0, 100


def drive(speed, angle):
    left.run_angle(speed, angle, wait=False)
    right.run_angle(speed, angle)


def calibrate():
    """Drive over the black and the white area of the base and read them."""
    global black, white
    drive(300, 40)
    black = color.reflection()
    wait(1000)
    drive(300, 50)
    white = color.reflection()
    wait(1000)


def light():
    """Reflected light: 0 is black, 100 is white."""
    if white == black:
        return 0
    return (color.reflection() - black) * 100 / (white - black)


calibrate()
right.run_angle(500, 60)

# Go on until white, black and white again
left.run(300)
right.run(300)
for wanted in (Color.WHITE, Color.BLACK, Color.WHITE):
    while color.color() != wanted:
        wait(5)
left.hold()
right.hold()

left.run_angle(100, 70)
wait(1000)
drive(200, 280)
wait(3000)

if light() > 20:
    # She is here
    module.run_angle(300, 45)
    drive(-500, 5.2 * 360)
    left.run_angle(-300, 570)
else:
    # She is on the other side
    drive(-300, 180)
    left.run_angle(-300, 330)
    drive(200, 180)
    left.run_angle(300, 300)
    drive(300, 180)
    module.run_angle(300, 45)
    drive(-500, 5.6 * 360)
    left.run_angle(-300, 560)
module.run_angle(-300, 45)
