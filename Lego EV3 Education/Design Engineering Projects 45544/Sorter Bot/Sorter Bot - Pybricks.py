"""
Sorter Bot

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Design Engineering robot (Core Set 45544).
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: chute (medium),  B and C: drive (large),  S3: color sensor,
        S4: ultrasonic sensor
Put up to five color squares in the chute and press any button of the brick,
except the center one. The robot drives each color to its place.

Pybricks cannot play the recorded sounds, so short beeps replace them.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import ColorSensor, Motor, UltrasonicSensor
from pybricks.parameters import Color, Port
from pybricks.tools import wait

# Distance to the wall in mm where each color goes. Other colors go with blue.
PLACES = {Color.BLUE: 350, Color.YELLOW: 200, Color.RED: 500}
BEEPS = {Color.BLUE: 400, Color.YELLOW: 700, Color.RED: 1000}

ev3 = EV3Brick()
chute = Motor(Port.A)
left = Motor(Port.B)
right = Motor(Port.C)
color = ColorSensor(Port.S3)
wall = UltrasonicSensor(Port.S4)


def drive(speed):
    # One motor is mounted the other way around
    left.run(speed)
    right.run(-speed)


def stop():
    left.brake()
    right.brake()


def drop():
    chute.run_angle(750, 360)


ev3.screen.draw_text(20, 50, "Load and press")
while not ev3.buttons.pressed():
    wait(10)
ev3.screen.clear()

for i in range(5):
    found = color.color()
    if found == Color.NONE:
        ev3.screen.draw_text(60, 50, "Stop")
        wait(2000)
        break
    if found == Color.GREEN:
        # Green has no place
        ev3.speaker.beep(200, 500)
        wait(3000)
        drop()
        continue
    ev3.speaker.beep(BEEPS.get(found, 400), 300)
    drive(200)
    while wall.distance() < PLACES.get(found, 350):
        wait(5)
    stop()
    drop()
    drive(-200)
    while wall.distance() > 100:
        wait(5)
    stop()
