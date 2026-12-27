"""
Initiate Launch

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Space Challenge (45570) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: launcher module (medium),  B and C: drive (large),  S3: color sensor
Goes to the launch site and hits the button to launch the rocket.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.ev3devices import ColorSensor, Motor
from pybricks.parameters import Port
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
left.run_angle(300, 160)

# Go to the launch site
left.run(500)
right.run(500)
wait(1000)
while light() <= 20:
    wait(5)
left.hold()
right.hold()
drive(300, 110)

module.run_angle(-1500, 601)
