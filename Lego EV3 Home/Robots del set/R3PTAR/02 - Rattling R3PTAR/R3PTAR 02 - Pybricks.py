"""
R3PTAR 02: Rattling R3PTAR

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: turns the body (medium),  D: head (large),  S4: infrared sensor
Shakes its tail, and strikes when something is near.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import InfraredSensor, Motor
from pybricks.parameters import Port, Stop
from pybricks.tools import multitask, run_task, wait

ev3 = EV3Brick()
body = Motor(Port.A)
head = Motor(Port.D)
ir = InfraredSensor(Port.S4)

striking = False


async def strike():
    global striking
    await head.run_time(-300, 1000)
    while True:
        if await ir.distance() < 30:
            striking = True
            await multitask(ev3.speaker.beep(2500, 300), head.run_time(1000, 1000))
            striking = False
            await head.run_time(-300, 1000)
        await wait(20)


async def rattle():
    while True:
        await body.run_time(150, 1000, then=Stop.COAST)
        for i in range(5):
            if not striking:            # one sound at a time
                await ev3.speaker.beep(1800, 40)
            await wait(40)
        await body.run_time(-150, 1000, then=Stop.COAST)
        await wait(1000)


run_task(multitask(strike(), rattle()))
