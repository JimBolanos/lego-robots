"""
Elephant

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Expansion Set (45560) model.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: legs (large),  B: trunk (large),  D: tip of the trunk (medium),
        S1: touch sensor,  S4: color sensor
Buttons UP / DOWN: walk forward / back, press more times to walk more
        LEFT: raise the trunk and roar,  RIGHT: pick up an object
(The original also roars with the center button, but in Pybricks it stops
the program.)

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import ColorSensor, Motor, TouchSensor
from pybricks.parameters import Button, Color, Port
from pybricks.tools import StopWatch, multitask, run_task, wait

ev3 = EV3Brick()
legs = Motor(Port.A)
trunk = Motor(Port.B)
tip = Motor(Port.D)
touch = TouchSensor(Port.S1)
color = ColorSensor(Port.S4)
timer = StopWatch()


async def roar():
    for tone in (400, 600, 800, 700):
        await ev3.speaker.beep(tone, 150)


async def raise_trunk(speed):
    trunk.run(speed)
    while not touch.pressed():
        await wait(5)
    trunk.brake()


async def go_home():
    """Find the end of both motors, roar, and lower the trunk."""
    tip.run(750)
    while await color.color() != Color.RED:
        await wait(5)
    tip.brake()
    await raise_trunk(-600)
    await multitask(roar(), wait(1000))
    await multitask(tip.run_angle(-600, 770), trunk.run_angle(900, 770))


async def lift_and_roar():
    await raise_trunk(-300)
    await trunk.run_angle(100, 30)
    await go_home()


async def grab():
    await go_home()
    await tip.run_angle(450, 400)
    await trunk.run_angle(-1000, 300)
    await tip.run_angle(-750, 350)
    await tip.run_time(-150, 1000)
    await trunk.run_angle(700, 500)
    await multitask(trunk.run_angle(300, 300), tip.run_angle(1500, 350))


async def main():
    await go_home()
    while True:
        # Count the presses until one second passes without any
        steps = 0
        timer.reset()
        while timer.time() < 1000:
            b = ev3.buttons.pressed()
            if Button.UP in b or Button.DOWN in b:
                steps += 1 if Button.UP in b else -1
                await ev3.speaker.beep(600 if Button.UP in b else 1200, 100)
                while ev3.buttons.pressed():
                    await wait(10)
                timer.reset()
            elif Button.LEFT in b:
                await lift_and_roar()
            elif Button.RIGHT in b:
                await grab()
            await wait(10)
        if steps:
            await legs.run_angle(1000, -900 * steps)


run_task(main())
