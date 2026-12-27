"""
Pen Arm

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Design Engineering robot (Core Set 45544).
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   B: turntable (large),  C: arm (large),  S2: gyro sensor,
        S3: color sensor,  S4: touch sensor
Put blue or white paper under the arm and press the touch sensor. The arm
draws two short lines and goes back.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import (ColorSensor, GyroSensor, Motor,
                                 TouchSensor)
from pybricks.parameters import Color, Port
from pybricks.tools import wait

ev3 = EV3Brick()
table = Motor(Port.B)
arm = Motor(Port.C)
gyro = GyroSensor(Port.S2)
color = ColorSensor(Port.S3)
touch = TouchSensor(Port.S4)


def show(text):
    ev3.screen.clear()
    ev3.screen.draw_text(40, 50, text)


def turn(speed, change):
    """Turn the table until the gyro sensor changes this much."""
    start = gyro.angle()
    table.run(speed)
    while abs(gyro.angle() - start) < change:
        wait(5)
    table.hold()


ev3.light.blink(Color.RED, [500, 500])
arm.run_angle(250, 30)
wait(1000)

while True:
    show("No paper")
    while color.color() not in (Color.BLUE, Color.WHITE):
        wait(10)
    ev3.light.on(Color.GREEN)
    show("Ready")
    while not touch.pressed():
        wait(10)

    # Turn 15 degrees, and then move the pen down or up. Four times.
    for speed, angle in ((-150, 15), (150, 25), (-150, 25), (250, 25)):
        turn(300, 15)
        wait(1000)
        arm.run_angle(speed, angle)
        wait(1000)
    turn(-300, 90)
