"""
BOBB3E

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) model.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: lift (medium),  B and C: drive (large),  S4: infrared sensor
Remote  channel 1. Left and right buttons drive, one for each side.
        Both left buttons lift, both right buttons lower.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import InfraredSensor, Motor
from pybricks.parameters import Button, Port
from pybricks.tools import multitask, run_task, wait

ev3 = EV3Brick()
lift = Motor(Port.A)
left = Motor(Port.B)
right = Motor(Port.C)
ir = InfraredSensor(Port.S4)

reversing = False


def side_speed(b, up, down):
    if up in b:
        return -500
    if down in b:
        return 500
    return 0


async def remote():
    global reversing
    while True:
        b = await ir.buttons(1)
        speed_b = speed_c = 0

        if Button.LEFT_UP in b and Button.LEFT_DOWN in b:
            lift.run(150)
        elif Button.RIGHT_UP in b and Button.RIGHT_DOWN in b:
            lift.run(-150)
        else:
            lift.brake()
            speed_b = side_speed(b, Button.LEFT_UP, Button.LEFT_DOWN)
            speed_c = side_speed(b, Button.RIGHT_UP, Button.RIGHT_DOWN)

        left.run(speed_b)
        right.run(speed_c)
        # The alarm sounds when it drives back, not when it turns on the spot
        reversing = speed_b + speed_c > 0
        await wait(20)


async def alarm():
    while True:
        if reversing:
            await ev3.speaker.beep(1000, 400)
            await wait(400)
        await wait(10)


ev3.screen.draw_text(40, 50, "BOBB3E!")
run_task(multitask(remote(), alarm()))
