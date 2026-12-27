"""
TRACK3R 05: Time Trial

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: Bi-blade Blender (medium),  B and C: tracks (large),
        S3: color sensor,  S4: infrared sensor
Remote  channel 1: each side moves one track
Go through the yellow, brown, blue and green circles, in this order, before the
time runs out. Each red line stops the blades and takes 50 points away.

Pybricks cannot play the recorded sounds, so short beeps replace them.
The high score is not saved when the program ends: write it in HISCORE.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import ColorSensor, InfraredSensor, Motor
from pybricks.parameters import Button, Color, Port
from pybricks.tools import StopWatch, multitask, run_task, wait

ev3 = EV3Brick()
tool = Motor(Port.A)
left = Motor(Port.B)
right = Motor(Port.C)
sensor = ColorSensor(Port.S3)
ir = InfraredSensor(Port.S4)
clock = StopWatch()

LIMIT = 60          # seconds
HISCORE = 0         # write your best score here

sensor.detectable_colors((Color.YELLOW, Color.BROWN, Color.BLUE, Color.GREEN,
                          Color.RED, Color.WHITE, Color.NONE))
color = Color.NONE
score = 999
bars = 0
started = False
finished = False
sounds = []         # tunes that wait for their turn


def side(up, down):
    return 750 if up else -750 if down else 0


async def eyes():
    # Only this task reads the color sensor.
    global color
    while True:
        color = await sensor.color()
        await wait(10)


async def remote():
    global started
    while True:
        b = await ir.buttons(1)
        l = side(Button.LEFT_UP in b, Button.LEFT_DOWN in b)
        r = side(Button.RIGHT_UP in b, Button.RIGHT_DOWN in b)
        if l or r:
            if not started:
                started = True
                clock.reset()
            left.run(l)
            right.run(r)
        else:
            left.stop()
            right.stop()
        await wait(20)


async def speaker():
    while True:
        if sounds:
            for tone in sounds.pop(0):
                await ev3.speaker.beep(tone, 120)
        await wait(20)


async def count():
    global score
    while not started:
        await wait(10)
    while not finished:
        await wait(60)
        score -= 1


async def blades():
    global score
    while not finished:
        tool.run(1125)
        ev3.light.on(Color.GREEN)
        while color != Color.RED and not finished:
            await wait(10)
        if finished:
            break
        tool.hold()
        ev3.light.on(Color.RED)
        sounds.append((1000, 600, 1000, 600))
        if started:
            score -= 50
        while color != Color.WHITE and not finished:
            await wait(10)
    tool.hold()


async def display():
    while True:
        done = finished
        ev3.screen.clear()
        ev3.screen.draw_text(0, 0, "HISCORE: " + str(HISCORE))
        ev3.screen.draw_text(0, 50, "HISCORE!" if done and score > HISCORE else "# " * bars)
        ev3.screen.draw_text(0, 100, "SCORE: " + str(score))
        if done:
            break
        await wait(100)


async def checkpoints():
    global bars, finished
    for target in (Color.YELLOW, Color.BROWN, Color.BLUE, Color.GREEN):
        while color != target:
            await wait(10)
        bars += 1
        if bars < 4:
            sounds.append((500, 600, 800))
    finished = True
    if clock.time() < LIMIT * 1000:
        sounds.append((500, 600, 800, 1000, 800, 1000))
    else:
        sounds.append((400, 350, 300, 250))


run_task(multitask(eyes(), remote(), speaker(), count(), blades(), display(), checkpoints()))
