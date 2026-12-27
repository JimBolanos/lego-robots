"""
Gyro Boy

Pybricks version of the EV3 Classroom program of this LEGO MINDSTORMS Education
EV3 robot (Core Set 45544).
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: right wheel (large),  D: left wheel (large),  C: arms (medium),
        S1: color sensor,  S2: gyro sensor,  S4: ultrasonic sensor
Hold the robot upright and still until the green light, then let it go.
Red: stop.  Green: forward.  White: back.  Blue and yellow: turn, each one to
a different side. It also turns when something is near.
(The original program checks green twice and never yellow. This version uses
yellow for the second one.)

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import (ColorSensor, GyroSensor, Motor,
                                 UltrasonicSensor)
from pybricks.parameters import Color, Port
from pybricks.tools import StopWatch, multitask, run_task, wait
from urandom import choice

ev3 = EV3Brick()
right = Motor(Port.A)
left = Motor(Port.D)
arms = Motor(Port.C)
color = ColorSensor(Port.S1)
gyro = GyroSensor(Port.S2)
eyes = UltrasonicSensor(Port.S4)

# Color: (drive speed, steering). None keeps the drive speed.
ORDERS = {
    Color.RED: (0, 0),
    Color.GREEN: (150, 0),
    Color.BLUE: (None, 70),
    Color.YELLOW: (None, -70),
    Color.WHITE: (-75, None),
}

state = "reset"
drive = 0
steering = 0


def show(text):
    ev3.screen.clear()
    ev3.screen.draw_text(40, 50, text)


async def gyro_offset():
    """Average speed of the gyro sensor when the robot is still."""
    while True:
        values = []
        for i in range(200):
            values.append(gyro.speed())
            await wait(4)
        if max(values) - min(values) < 2:
            return sum(values) / 200


async def balance():
    """Keep the robot upright until it falls down."""
    offset = await gyro_offset()
    ready()
    right.reset_angle(0)
    left.reset_angle(0)
    clock = StopWatch()
    fall = StopWatch()
    loops = 0
    body = -0.25
    wheels = 0
    total = 0
    changes = [0, 0, 0, 0]

    while fall.time() < 1000:
        # Average time of each loop, in seconds
        period = clock.time() / 1000 / loops if loops else 0.014
        period = max(period, 0.001)
        loops += 1

        # Angle and speed of the body
        speed = gyro.speed()
        offset = 0.0005 * speed + 0.9995 * offset
        body_speed = speed - offset
        body += body_speed * period

        # Angle and speed of the wheels
        previous = total
        total = left.angle() + right.angle()
        changes = [total - previous] + changes[:3]
        wheels += changes[0] - drive * period
        wheel_speed = sum(changes) / 4 / period

        power = (0.8 * body_speed + 15 * body + 0.08 * wheel_speed
                 + 0.12 * wheels - 0.01 * drive)
        power = max(-100, min(100, power))
        left.dc(max(-100, min(100, power - 0.1 * steering)))
        right.dc(max(-100, min(100, power + 0.1 * steering)))

        # Full power for one second: it fell down
        if abs(power) < 100:
            fall.reset()
        await wait(5)


def ready():
    global state
    show("Awake")
    ev3.light.on(Color.GREEN)
    state = "ready"


async def main():
    global state, drive, steering
    while True:
        state = "reset"
        drive = 0
        steering = 0
        show("Zzz...")
        ev3.light.off()
        await balance()

        state = "fell"
        left.stop()
        right.stop()
        ev3.light.on(Color.RED)
        show("Ouch!")
        await ev3.speaker.beep(150, 500)
        await wait(3000)


async def sleep(ms):
    """Wait, but only while the robot is up."""
    for i in range(ms // 100):
        if state in ("reset", "fell"):
            return
        await wait(100)


async def orders():
    """Change the speed and the steering with the sensors."""
    global state, drive, steering
    while True:
        if state == "ready":
            await ev3.speaker.beep(1000, 200)
            drive = 40
            await sleep(4000)
            drive = 0
            if state == "ready":
                state = "sensors"

        elif state == "sensors":
            order = ORDERS.get(await color.color())
            if order:
                await ev3.speaker.beep(2093, 100)
                if order[0] is not None:
                    drive = order[0]
                if order[1] is not None:
                    steering = order[1]

            if await eyes.distance() < 250:
                # Something is near: move the arms, go back and turn
                before = drive
                steering = 0
                drive = -10
                await arms.run_angle(450, 30)
                await arms.run_angle(-450, 60)
                await arms.run_angle(450, 30)
                steering = choice((70, -70))
                await sleep(4000)
                await ev3.speaker.beep(2093, 100)
                drive = before
                steering = 0
        await wait(100)


run_task(multitask(main(), orders()))
