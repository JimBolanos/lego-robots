"""
EV3D4

Pybricks version of the EV3-G programs of this LEGO MINDSTORMS EV3 (31313) model.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: head (medium),  B and C: drive (large),
        S1: touch sensor,  S3: color sensor,  S4: infrared sensor
MODE    1 = remote control
        2 = follows the beacon of the remote
        3 = remote control, plus random reactions to the touch sensor
            and to the color red
Remote  channel 1. In this robot the left buttons move motor C.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import ColorSensor, InfraredSensor, Motor, TouchSensor
from pybricks.parameters import Button, Color, ImageFile, Port
from pybricks.tools import multitask, run_task, wait
from urandom import randint

MODE = 3

ev3 = EV3Brick()
head = Motor(Port.A)
left = Motor(Port.B)
right = Motor(Port.C)
ir = InfraredSensor(Port.S4)

state = 0        # what the wheels do after a reaction: 0 = nothing


# ---------- Drive ----------

def drive(speed_b, speed_c):
    left.run(speed_b)
    right.run(speed_c)


def brake():
    left.brake()
    right.brake()


def remote_drive(b):
    left_up, left_down = Button.LEFT_UP in b, Button.LEFT_DOWN in b
    right_up, right_down = Button.RIGHT_UP in b, Button.RIGHT_DOWN in b
    if left_up and right_up:
        drive(-750, -750)
    elif left_down and right_down:
        drive(750, 750)
    elif left_up and right_down:
        drive(750, -375)
    elif left_down and right_up:
        drive(-375, 750)
    elif left_up or left_down:
        right.run(-750 if left_up else 750)
    elif right_up or right_down:
        left.run(-750 if right_up else 750)


async def remote_control():
    while True:
        b = await ir.buttons(1)
        if b:
            back = Button.LEFT_DOWN in b or Button.RIGHT_DOWN in b
            ev3.light.on(Color.RED if back else Color.GREEN)
            remote_drive(b)
        else:
            brake()
        await wait(20)


async def follow_beacon():
    while True:
        distance, angle = await ir.beacon(1)
        if distance is None:
            brake()
            ev3.light.on(Color.GREEN)
        else:
            # The original sends the turn and the drive orders at the same time.
            # Here both are added, so that it turns while it drives.
            turn = -375 if angle < 0 else 375 if angle > 0 else 0
            near = distance < 10
            speed = 375 if near else -375
            ev3.light.on(Color.ORANGE if near else Color.RED)
            drive(speed + turn, speed - turn)
        await wait(20)


# ---------- Reactions (MODE 3) ----------

async def blips(*tones):
    for tone in tones:
        await ev3.speaker.beep(tone, 80)
        await wait(40)


async def nod(first, times):
    for i in range(times):
        await head.run_angle(750, first)
        await head.run_angle(750, -2 * first)
        await head.run_angle(750, first)


async def lights():
    for i in range(2):
        await blips(1200)
        for color in (Color.ORANGE, Color.GREEN, Color.RED):
            ev3.light.on(color)
            await wait(100)
    await blips(1500)


async def walk():
    await blips(800, 600, 500, 600, 500)
    await nod(100, 1)
    ev3.light.on(Color.RED)


async def overpower():
    await blips(300, 400, 500, 600)
    await nod(-100, 3)
    await blips(1500)


async def power_down():
    await nod(100, 2)
    await blips(900, 700, 500, 300, 1200, 1000, 1500)


async def disco():
    for i in range(3):
        for color, tone in ((Color.ORANGE, 1000), (Color.RED, 1800), (Color.GREEN, 1500)):
            ev3.light.on(color)
            await blips(tone)


REACTIONS = ((lights, 1), (walk, 2), (overpower, 3), (power_down, 2), (disco, 3))
busy = False


async def react(last, move):
    """Do one of the first reactions of the list, by chance."""
    global state, busy
    if busy:
        return
    busy = True
    action, new_state = REACTIONS[randint(0, last)]
    if move or action is lights:
        state = new_state
    await action()
    busy = False


async def touch_task():
    touch = TouchSensor(Port.S1)
    while True:
        if touch.pressed():
            await react(4, True)
        await wait(20)


async def color_task():
    sensor = ColorSensor(Port.S3)
    while True:
        if await sensor.color() == Color.RED:
            await react(3, False)
        await wait(20)


async def both(speed_b, speed_c, angle):
    await multitask(left.run_angle(speed_b, angle), right.run_angle(speed_c, angle))


async def main_drive():
    global state
    ev3.screen.load_image(ImageFile.EV3)
    while True:
        b = await ir.buttons(1)
        if b:
            remote_drive(b)
        else:
            brake()
            if state == 1:            # turn to both sides
                await both(750, -750, 540)
                await both(-750, 750, 540)
            elif state == 2:          # back and forward
                await both(750, 750, 180)
                await both(-750, -750, 180)
            elif state == 3:          # forward and back
                await both(-750, -750, 180)
                await both(750, 750, 180)
            state = 0
        await wait(20)


if MODE == 1:
    run_task(remote_control())
elif MODE == 2:
    run_task(follow_beacon())
else:
    run_task(multitask(main_drive(), touch_task(), color_task()))
