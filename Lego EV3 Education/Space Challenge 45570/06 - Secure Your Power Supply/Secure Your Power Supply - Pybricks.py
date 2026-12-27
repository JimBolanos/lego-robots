"""
Secure Your Power Supply

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Space Challenge (45570) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: solar module (medium),  B and C: drive (large),  S3: color sensor
Goes to the solar panel and turns its axle until it opens.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.ev3devices import ColorSensor, Motor
from pybricks.parameters import Color, Port
from pybricks.tools import wait

module = Motor(Port.A)
left = Motor(Port.B)
right = Motor(Port.C)
color = ColorSensor(Port.S3)
black, white = 0, 100


def drive(speed, angle):
    left.run_angle(speed, angle, wait=False)
    right.run_angle(speed, angle)


def calibrate():
    """Drive over the black and the white area of the base and read them."""
    global black, white
    drive(300, 45)
    black = color.reflection()
    wait(1000)
    drive(300, 55)
    white = color.reflection()
    wait(1000)


def light():
    """Reflected light: 0 is black, 100 is white."""
    if white == black:
        return 0
    return (color.reflection() - black) * 100 / (white - black)


calibrate()

# Stop at the black line and turn
left.run(300)
right.run(300)
while light() >= 50:
    wait(5)
left.hold()
right.hold()
wait(1000)
left.run_angle(300, 185)

# Go to the green area
left.run(200)
right.run(200)
while color.color() != Color.GREEN:
    wait(5)
left.hold()
right.hold()
drive(200, 30)

# Correct the direction with the light of the edge
right.run_angle(200, (light() - 55) * 1.65)

# Push and turn the axle of the panel
module.run(1500)
drive(300, 432)
wait(3000)
module.brake()

# Go back in a soft curve
left.run_angle(-300, 4 * 360, wait=False)
right.run_angle(-270, 4 * 360 * 0.9)
