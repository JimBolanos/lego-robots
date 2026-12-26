"""
ROBODOZ3R

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) model.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: shovel (medium),  B and C: drive (large),
        S1: touch sensor,  S4: infrared sensor
Remote  channel 1 drives, channel 4 (left buttons) moves the shovel.
Press the touch sensor to change between remote control and automatic.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import InfraredSensor, Motor, TouchSensor
from pybricks.parameters import Button, Port
from pybricks.tools import wait

ev3 = EV3Brick()
shovel = Motor(Port.A)
left = Motor(Port.B)
right = Motor(Port.C)
touch = TouchSensor(Port.S1)
ir = InfraredSensor(Port.S4)


def drive(speed_b, speed_c):
    left.run(speed_b)
    right.run(speed_c)


def brake():
    left.brake()
    right.brake()


def move_shovel():
    b = ir.buttons(4)
    if Button.LEFT_UP in b:
        shovel.run(150)
    elif Button.LEFT_DOWN in b:
        shovel.run(-150)
    else:
        shovel.hold()


def remote_drive():
    # In this robot the left buttons move motor C and the right buttons motor B
    b = ir.buttons(1)
    speed_b = speed_c = 0
    if Button.LEFT_UP in b:
        speed_c = -500
    elif Button.LEFT_DOWN in b:
        speed_c = 500
    if Button.RIGHT_UP in b:
        speed_b = -500
    elif Button.RIGHT_DOWN in b:
        speed_b = 500
    drive(speed_b, speed_c)


def automatic():
    if ir.distance() < 50:
        brake()
        wait(1000)
        drive(300, 300)      # back
        wait(1000)
        drive(500, -500)     # turn
        wait(1000)
        brake()
    else:
        drive(-500, -500)


def change_mode():
    """Brake sound, and wait until the touch sensor is released."""
    brake()
    ev3.speaker.beep(200, 300)
    while touch.pressed():
        wait(10)


ev3.screen.draw_text(20, 50, "RoboDoz3r")
ev3.speaker.beep(100, 500)

while True:
    while not touch.pressed():
        move_shovel()
        remote_drive()
        wait(20)
    change_mode()
    while not touch.pressed():
        automatic()
        wait(20)
    change_mode()
