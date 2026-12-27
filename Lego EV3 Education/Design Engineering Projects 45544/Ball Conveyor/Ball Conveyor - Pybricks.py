"""
Ball Conveyor

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Design Engineering robot (Core Set 45544).
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: conveyor (large),  D: ramp (medium),  S3: color sensor,
        S4: touch sensor
Put the steel ball on the conveyor. It goes up, falls on the ramp, and the
ramp sends it to one side or the other. Sometimes it stays there.

Pybricks cannot play the recorded sounds, so short beeps replace them.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import ColorSensor, Motor, TouchSensor
from pybricks.parameters import Color, Port
from pybricks.tools import wait
from urandom import choice

ev3 = EV3Brick()
conveyor = Motor(Port.A)
ramp = Motor(Port.D)
color = ColorSensor(Port.S3)
touch = TouchSensor(Port.S4)

while True:
    # Wait for the ball and lift it
    while color.reflection() < 3:
        wait(10)
    wait(500)
    conveyor.run_angle(-300, 450)
    while not touch.pressed():
        wait(5)

    side = choice((1, 0, -1))
    if side == -1:
        ev3.light.on(Color.RED)
        ev3.speaker.beep(400, 200)
        wait(1000)
    else:
        ev3.light.on(Color.GREEN if side else Color.ORANGE)
        speed = -450 if side else 450
        ramp.run_angle(speed, 20)
        wait(1000)
        ramp.run_angle(-speed, 20)
    conveyor.run_angle(300, 450)
