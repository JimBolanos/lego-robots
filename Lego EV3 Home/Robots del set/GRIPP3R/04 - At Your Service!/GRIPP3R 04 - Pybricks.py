"""
GRIPP3R 04: At Your Service!

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: gripper (medium),  B and C: drive (large),
        S1: touch sensor,  S4: infrared sensor
Remote  channel 1: each side moves one track, and the beacon button
        opens or closes the gripper
The touch sensor is pressed when the gripper is open.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.ev3devices import InfraredSensor, Motor, TouchSensor
from pybricks.parameters import Button, Port
from pybricks.tools import wait

grip = Motor(Port.A)
left = Motor(Port.B)
right = Motor(Port.C)
touch = TouchSensor(Port.S1)
ir = InfraredSensor(Port.S4)


def side(motor, speed, up, down):
    if up:
        motor.run(speed)
    elif down:
        motor.run(-speed)
    else:
        motor.stop()


old = None

while True:
    b = ir.buttons(1)
    if b != old:                    # only when the buttons change
        old = b
        side(left, 750, Button.LEFT_UP in b, Button.LEFT_DOWN in b)
        side(right, 750, Button.RIGHT_UP in b, Button.RIGHT_DOWN in b)
        if Button.BEACON in b:
            grip.run_time(1125 if touch.pressed() else -1125, 1000)
    wait(20)
