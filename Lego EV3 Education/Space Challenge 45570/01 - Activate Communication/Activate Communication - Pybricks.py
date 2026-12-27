"""
Activate Communication

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Space Challenge (45570) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   B and C: drive (large),  S3: color sensor,  S4: ultrasonic sensor
Goes to the satellite dish and pushes it until it stands up.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.ev3devices import ColorSensor, Motor, UltrasonicSensor
from pybricks.parameters import Port
from pybricks.tools import wait

left = Motor(Port.B)
right = Motor(Port.C)
color = ColorSensor(Port.S3)
eyes = UltrasonicSensor(Port.S4)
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
drive(300, 360)

# Cross the white line
left.run(200)
right.run(200)
while light() <= 50:
    wait(5)
while light() >= 50:
    wait(5)
left.hold()
right.hold()

# Turn to the dish and go to it
left.run_angle(-300, 130)
left.run(200)
right.run(200)
while eyes.distance() > 40:
    wait(5)
left.hold()
right.hold()

# Push, and go back to the base in a soft curve
drive(200, 200)
left.run_angle(-297, 3.7 * 360 * 0.9, wait=False)
right.run_angle(-330, 3.7 * 360)
