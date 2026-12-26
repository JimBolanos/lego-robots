"""
DINOR3X

Pybricks version of the EV3-G programs of this LEGO MINDSTORMS EV3 (31313) model.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: jaw (medium),  B and C: legs (large),
        S1: touch sensor (leg position),  S4: infrared sensor
MODE    1 = aligns the legs and walks
        2 = walks, and roars and goes back when something is near
        3 = the same, and then it turns to another direction

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import InfraredSensor, Motor, TouchSensor
from pybricks.parameters import Port
from pybricks.tools import multitask, run_task, wait
from urandom import randint

MODE = 3

ev3 = EV3Brick()
jaw = Motor(Port.A)
left = Motor(Port.B)
right = Motor(Port.C)
touch = TouchSensor(Port.S1)
ir = InfraredSensor(Port.S4)


async def wait_touch(pressed):
    while touch.pressed() != pressed:
        await wait(5)


async def align_leg(motor):
    motor.run(400)
    await wait_touch(True)
    motor.hold()
    await motor.run_angle(500, -72)


async def calibrate_legs():
    """The touch sensor finds the same position for both sides."""
    left.run(100)
    right.run(200)
    await wait_touch(False)
    left.hold()
    right.hold()
    await align_leg(left)
    await align_leg(right)
    left.reset_angle(0)
    right.reset_angle(0)


async def leg_to(motor, target):
    """Move a leg to a position of its turn, by the short way."""
    angle = motor.angle()
    angle -= round(angle / 360) * 360
    await motor.run_angle(1000, target - angle)


async def legs_to(b, c):
    await leg_to(left, b)
    await leg_to(right, c)


async def both(speed_b, speed_c, angle):
    await multitask(left.run_angle(speed_b, angle), right.run_angle(speed_c, angle))


async def close_jaw(time):
    jaw.dc(20)
    await wait(time)
    jaw.stop()


async def go_away():
    await both(750, 750, 3 * 360)
    if MODE == 3:
        await legs_to(180, 0)         # the legs are opposite: now it can turn
        speed = 600 if randint(0, 1) else -600
        await both(speed, -speed, randint(3, 10) * 360)


async def shake_jaw():
    await jaw.run_time(-600, 50)
    await jaw.run_time(600, 50)


async def roar():
    await jaw.run_angle(600, -60)
    for i in range(12):
        await multitask(ev3.speaker.beep(90 + 10 * (i % 3), 90), shake_jaw())
    await close_jaw(500)


async def main():
    await calibrate_legs()
    if MODE > 1:
        await close_jaw(1000)
    while True:
        if MODE == 3:
            await legs_to(0, 0)
        left.run(-400)
        right.run(-400)
        while MODE == 1 or await ir.distance() >= 25:
            await wait(10)
        left.hold()
        right.hold()
        await multitask(go_away(), roar())


run_task(main())
