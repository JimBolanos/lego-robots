"""
EV3RSTORM 03: Stay Out of the Dark

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: weapon (medium),  B and C: legs (large),
        S1: touch sensor,  S3: color sensor
Skates, and goes back and turns when it gets dark. The touch sensor turns the blades.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import ColorSensor, Motor, TouchSensor
from pybricks.parameters import Port
from pybricks.tools import StopWatch, multitask, run_task, wait

ev3 = EV3Brick()
blades = Motor(Port.A)
left = Motor(Port.B)
right = Motor(Port.C)
touch = TouchSensor(Port.S1)
sensor = ColorSensor(Port.S3)
clock = StopWatch()

DARK = 25     # less light than this is dark


def show(text):
    ev3.screen.clear()
    ev3.screen.draw_text(40, 50, text)



def skate(power):
    # Pushes with one side and then with the other, 1.5 seconds each.
    if clock.time() % 3000 < 1500:
        left.run(power / 2)
        right.run(power)
    else:
        left.run(power)
        right.run(power / 2)


async def tank(left_speed, right_speed, time):
    await multitask(left.run_time(left_speed, time), right.run_time(right_speed, time))


async def legs():
    show("O   O")
    while True:
        if await sensor.ambient() < DARK:
            show("O_  O_")
            await tank(-800, -1000, 1500)
            show("_O  _O")
            await tank(-1000, 1000, 1500)
            show("O   O")
        else:
            skate(1000)
        await wait(20)


async def weapon():
    while True:
        if touch.pressed():
            for tone in (500, 400, 500, 400):      # laughs
                await ev3.speaker.beep(tone, 100)
            await blades.run_angle(1500, 2160)
        await wait(20)


run_task(multitask(legs(), weapon()))
