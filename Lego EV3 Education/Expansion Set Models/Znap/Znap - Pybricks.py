"""
Znap

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Expansion Set (45560) model.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A and D: drive (large),  B: mouth (medium),  S3: ultrasonic sensor
Znap moves around. If something comes closer than 40 cm it stops and hisses,
and if it is closer than 25 cm it bites.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import Motor, UltrasonicSensor
from pybricks.parameters import Port
from pybricks.tools import multitask, run_task, wait
from urandom import randint

ev3 = EV3Brick()
left = Motor(Port.A)
right = Motor(Port.D)
mouth = Motor(Port.B)
eyes = UltrasonicSensor(Port.S3)


async def drive(left_speed, right_speed):
    """Drive 1, 2 or 3 turns of the wheels."""
    angle = 360 * randint(1, 3)
    await multitask(left.run_angle(left_speed, angle),
                    right.run_angle(right_speed, angle))


async def wander():
    while True:
        await drive(1000, -1000)
        await drive(-1000, 1000)
        await drive(-1000, -1000)


async def wait_visitor():
    while await eyes.distance() >= 400:
        await wait(10)


async def scare():
    if await eyes.distance() < 250:
        # Too close: roar and bite
        mouth.run(-1500)
        await ev3.speaker.beep(150, 250)
        mouth.brake()
        await wait(1000)
    else:
        mouth.run_angle(-1500, 120, wait=False)
        await ev3.speaker.beep(2000, 400)
    await mouth.run_time(1500, 1000)
    await wait(500)


async def main():
    while True:
        await multitask(wander(), wait_visitor(), race=True)
        left.brake()
        right.brake()
        await multitask(scare(), wait(2000))


run_task(main())
