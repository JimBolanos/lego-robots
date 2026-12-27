"""
Insect

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Design Engineering robot (Core Set 45544).
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A and D: legs (large),  S1: touch sensor,  S4: ultrasonic sensor
The insect moves around. If something comes closer than 15 cm it runs away,
until you press the touch sensor.

Pybricks cannot play the recorded sounds, so short beeps replace them.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import Motor, TouchSensor, UltrasonicSensor
from pybricks.parameters import Color, Port
from pybricks.tools import multitask, run_task, wait

ev3 = EV3Brick()
left = Motor(Port.A)
right = Motor(Port.D)
touch = TouchSensor(Port.S1)
eyes = UltrasonicSensor(Port.S4)


async def wander():
    speed = 500
    while True:
        await multitask(left.run_time(speed, 3000),
                        right.run_time(-speed, 3000))
        await wait(250)
        speed = -speed


async def wait_visitor():
    while await eyes.distance() >= 150:
        await wait(10)


async def main():
    ev3.light.on(Color.GREEN)
    await multitask(wander(), wait_visitor(), race=True)

    # Run away
    ev3.light.blink(Color.ORANGE, [250, 250])
    left.run(1000)
    right.run(1000)
    while not touch.pressed():
        await wait(10)
    left.brake()
    right.brake()
    for i in range(3):
        await ev3.speaker.beep(3000, 50)
        await wait(50)


run_task(main())
