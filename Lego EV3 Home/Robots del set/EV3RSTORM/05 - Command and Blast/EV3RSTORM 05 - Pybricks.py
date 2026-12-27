"""
EV3RSTORM 05: Command and Blast

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: bazooka (medium),  B and C: legs (large),
        S1: touch sensor,  S3: color sensor,  S4: infrared sensor
Remote  channel 1: each side moves one leg
The touch sensor shoots up when it is dark and down when there is light.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import ColorSensor, InfraredSensor, Motor, TouchSensor
from pybricks.parameters import Button, Port
from pybricks.tools import StopWatch, multitask, run_task, wait

ev3 = EV3Brick()
bazooka = Motor(Port.A)
left = Motor(Port.B)
right = Motor(Port.C)
touch = TouchSensor(Port.S1)
sensor = ColorSensor(Port.S3)
ir = InfraredSensor(Port.S4)
clock = StopWatch()

DARK = 25     # less light than this is dark


def skate(power):
    # Pushes with one side and then with the other, 1.5 seconds each.
    if clock.time() % 3000 < 1500:
        left.run(power / 2)
        right.run(power)
    else:
        left.run(power)
        right.run(power / 2)


def side(up, down):
    return 1000 if up else -1000 if down else 0


async def remote():
    while True:
        b = await ir.buttons(1)
        l = side(Button.LEFT_UP in b, Button.LEFT_DOWN in b)
        r = side(Button.RIGHT_UP in b, Button.RIGHT_DOWN in b)
        if l and l == r:
            skate(l)                     # both sides the same way
        elif l or r:
            left.run(l)
            right.run(r)
        else:
            left.stop()
            right.stop()
        await wait(20)


async def shoot():
    while True:
        if touch.pressed():
            if await sensor.ambient() < DARK:
                await ev3.speaker.beep(900, 200)
                await bazooka.run_angle(-1500, 1080)
            else:
                await ev3.speaker.beep(400, 200)
                await bazooka.run_angle(1500, 1080)
        await wait(20)


ev3.screen.draw_text(75, 50, "(+)")
run_task(multitask(remote(), shoot()))
