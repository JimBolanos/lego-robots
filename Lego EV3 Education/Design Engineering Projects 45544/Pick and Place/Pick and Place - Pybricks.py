"""
Pick and Place

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Design Engineering robot (Core Set 45544).
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   B: turntable (large),  C: grabber (large),  S2: gyro sensor,
        S3: color sensor,  S4: touch sensor
Takes the cube, turns 45 degrees and leaves it there, again and again.
Safety: cover the color sensor with your hand and everything stops.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.ev3devices import (ColorSensor, GyroSensor, Motor,
                                 TouchSensor)
from pybricks.parameters import Port
from pybricks.tools import multitask, run_task, wait

DARK = 10         # less light than this stops the robot

table = Motor(Port.B)
grabber = Motor(Port.C)
gyro = GyroSensor(Port.S2)
color = ColorSensor(Port.S3)
touch = TouchSensor(Port.S4)


async def work():
    while True:
        # Turn to the start position and take the cube
        table.run(250)
        while not touch.pressed():
            await wait(5)
        gyro.reset_angle(0)
        table.hold()
        await grabber.run_time(-200, 500)
        await wait(1000)

        # Turn 45 degrees and leave it
        table.run(-250)
        while gyro.angle() > -45:
            await wait(5)
        table.hold()
        await wait(1000)
        await grabber.run_time(200, 500)
        await wait(1000)


async def wait_dark():
    while await color.ambient() >= DARK:
        await wait(10)


async def main():
    await multitask(work(), wait_dark(), race=True)
    table.brake()
    grabber.brake()


run_task(main())
