"""
KRAZ3

Pybricks version of the EV3-G programs of this LEGO MINDSTORMS EV3 (31313) model.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: head and arms (medium),  B and C: drive (large),
        S1: touch sensor,  S3: color sensor,  S4: infrared sensor
MODE    1 = remote control
        2 = remote control, kung fu with the touch sensor, head with the beacon button
        3 = remote control, and a reaction for each color
        4 = follows the beacon of the remote
Remote  channel 1

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import ColorSensor, InfraredSensor, Motor, TouchSensor
from pybricks.parameters import Button, Color, Port
from pybricks.tools import multitask, run_task, wait
from urandom import randint

MODE = 3

ev3 = EV3Brick()
head = Motor(Port.A)
left = Motor(Port.B)
right = Motor(Port.C)
ir = InfraredSensor(Port.S4)


buttons = ()     # buttons of the remote that are pressed now


def side(motor, b, up, down):
    if up in b:
        motor.run(-750)
    elif down in b:
        motor.run(750)
    else:
        motor.stop()


async def remote():
    global buttons
    while True:
        b = buttons = await ir.buttons(1)
        side(left, b, Button.LEFT_UP, Button.LEFT_DOWN)
        side(right, b, Button.RIGHT_UP, Button.RIGHT_DOWN)
        await wait(20)


async def kung_fu():
    touch = TouchSensor(Port.S1)
    while True:
        if touch.pressed():
            await ev3.speaker.beep(900, 100)
            await head.run_angle(750, 360)
        elif Button.BEACON in buttons:
            head.run(165)
        else:
            head.hold()
        await wait(20)


async def colors():
    sensor = ColorSensor(Port.S3)
    sensor.detectable_colors((Color.YELLOW, Color.RED, Color.BROWN, Color.GREEN,
                              Color.BLUE, Color.NONE))
    notes = ev3.speaker.play_notes
    while True:
        c = await sensor.color()
        if c == Color.YELLOW:         # sneezes
            await head.run_angle(-1290, 360)
            await notes(["E4/8", "C4/8"])
            await wait(500)
            await notes(["C5/16", "C6/8"])
            await wait(500)
        elif c == Color.RED:          # gets angry
            for i in range(randint(1, 6)):
                await ev3.speaker.beep(150, 80)
                await wait(80)
            ev3.light.on(Color.RED)
            await head.run_angle(255, 360)
            await notes(["C4/8", "E4/8", "G4/8", "C5/4"])
        elif c == Color.BROWN:        # cries
            await wait(1000)
            await head.run_angle(-300, 360)
            await notes(["E4/4", "D4/4", "C4/2"])
        elif c == Color.GREEN:        # says yes
            await head.run_angle(-600, 360)
            await notes(["G4/8", "C5/8"])
            await wait(1000)
        elif c == Color.BLUE:         # is happy
            await notes(["C5/8", "E5/8", "G5/8"])
            await head.run_angle(1125, 360)
            await notes(["C6/16", "G6/16", "C7/16"])
        ev3.light.off()
        await wait(20)


async def follow():
    while True:
        distance, angle = await ir.beacon(1)
        if distance is None:
            left.brake()
            right.brake()
        else:
            # The original sends the turn and the drive orders at the same time.
            # Here both are added, so that it turns while it drives.
            turn = -375 if angle < 0 else 375 if angle > 0 else 0
            if distance < 20:         # too near: go back
                ev3.light.on(Color.ORANGE)
                speed = 500
            elif distance > 50:       # too far: go to the remote
                ev3.light.on(Color.RED)
                speed = -500
            else:
                ev3.light.on(Color.GREEN)
                speed = 0
            left.run(speed + turn)
            right.run(speed - turn)
        await wait(20)


if MODE == 1:
    run_task(remote())
elif MODE == 2:
    run_task(multitask(remote(), kung_fu()))
elif MODE == 3:
    run_task(multitask(remote(), colors()))
else:
    run_task(follow())
