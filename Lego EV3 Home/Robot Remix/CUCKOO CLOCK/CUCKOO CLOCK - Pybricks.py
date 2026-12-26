"""
CUCKOO CLOCK

Pybricks version of the EV3-G programs of this LEGO MINDSTORMS EV3 (31313) model.
IN TESTING: checked in a simulator, not yet run on a real robot.

LEGO Technic 42052 + EV3 31313

Ports   A: hands of the clock (medium),  B: cuckoo,  C: gong (large),
        S1: touch sensor (cuckoo inside),  S3: color sensor (hands),
        S4: infrared sensor
MODE    1 = clock,  2 = cuckoo tricks when you come near,  3 = gong when you
        come near,  4 = complete clock with cuckoo and alarm
MODE 4  put your hand near the sensor, turn the hands to the time of the alarm,
        and put your hand near again to go back to the clock.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import ColorSensor, InfraredSensor, Motor, TouchSensor
from pybricks.parameters import Color, Port, Stop
from pybricks.tools import StopWatch, multitask, run_task, wait
from urandom import randint

MODE = 4

TURN = 4320           # degrees of motor A for 12 hours: 360 for an hour, 6 for a minute

ev3 = EV3Brick()
timer = StopWatch()
if MODE in (1, 4):
    hands = Motor(Port.A)
    color = ColorSensor(Port.S3)
    color.detectable_colors((Color.RED, Color.WHITE, Color.NONE))
if MODE in (2, 4):
    bird = Motor(Port.B)
    touch = TouchSensor(Port.S1)
if MODE in (3, 4):
    gong = Motor(Port.C)
if MODE > 1:
    ir = InfraredSensor(Port.S4)

now = 0               # time, in degrees of the hands
alarm = 1800          # time of the alarm
mode = "Clock"        # "Clock", "Alarm" (setting it) or "Busy" (moving the hands)
singing = False       # no clicks while the cuckoo or the gong sounds


# ---------- Hands ----------

async def wait_color(wanted):
    while await color.color() != wanted:
        await wait(5)


async def find_hands():
    """Find the red mark and go to its center. Return the time of the hands."""
    hands.run(1125)
    await wait_color(Color.WHITE)
    await wait_color(Color.NONE)
    hands.run(150)
    await wait_color(Color.RED)
    hands.run(-150)
    await wait_color(Color.NONE)
    hands.hold()
    start = hands.angle()
    hands.run(150)
    await wait_color(Color.RED)
    await wait_color(Color.NONE)
    hands.hold()
    await hands.run_angle(150, (start - hands.angle()) / 2)
    await wait(1000)
    time = (TURN - hands.angle()) % TURN
    hands.reset_angle(0)
    return time


def read_hands():
    return round(hands.angle() / 6) * 6 % TURN


async def turn_hands(time):
    """Turn the hands forward to a time: fast, and slow at the end."""
    angle = (time - hands.angle()) % TURN
    if angle > 400:
        await hands.run_angle(1125, angle - 300)
        angle = (time - hands.angle()) % TURN
    if angle < TURN - 6:              # less than a minute too far is fine
        await hands.run_angle(150, angle)
    hands.stop()


async def clock():
    """A click each second, and the hands move each minute."""
    global now, mode
    second = 0
    while True:
        while timer.time() < (second + 1) * 1000:
            await wait(5)
        second += 1
        if mode == "Clock" and not singing:
            await ev3.speaker.beep(2000, 5)
        if second % 60 == 0:
            now = (now + 6) % TURN
            if mode == "Clock":
                mode = "Busy"
                await turn_hands(now)
                mode = "Clock"


# ---------- Cuckoo ----------

async def bird_in():
    bird.run(-250)
    while not touch.pressed():
        await wait(5)
    bird.run(30)
    while touch.pressed():
        await wait(5)
    bird.hold()
    await wait(50)
    bird.stop()


async def cuckoo():
    await ev3.speaker.play_notes(["E5/8", "C5/4"], 200)
    await bird.run_time(250, 50, then=Stop.COAST)
    await bird.run_time(750, 100, then=Stop.COAST)
    await wait(200)
    await bird_in()


async def trick(number):
    if number == 1:                   # looks out three times
        for i in range(3):
            await bird.run_time(250, 120)
            await bird_in()
    elif number == 2:                 # comes out slowly
        await bird.run_time(150, 400)
        await wait(1000)
        await bird_in()
    elif number == 3:                 # comes out and dances
        await bird.run_time(250, 480)
        for i in range(3):
            await bird.run_time(-250, 200)
            await bird.run_time(250, 200)
        await bird_in()
    elif number == 4:
        await cuckoo()
    else:                             # pecks
        await bird.run_time(400, 300)
        for i in range(3):
            await bird.run_time(750, 150)
            await bird.run_time(-750, 150)
        await bird_in()


async def wait_near(distance):
    while await ir.distance() >= distance:
        await wait(10)


async def wait_far(distance):
    while await ir.distance() < distance:
        await wait(10)


async def tricks():
    await bird_in()
    while True:
        await wait_near(10)
        if randint(0, 1):             # sometimes it waits until you go away
            await wait_far(11)
        await trick(randint(1, 5))


# ---------- Gong ----------

async def lift_gong():
    gong.dc(30)
    await wait(1000)
    gong.hold()
    await wait(500)
    gong.stop()


async def ring_gong():
    await gong.run_angle(500, -110, then=Stop.COAST)
    await ev3.speaker.play_notes(["C4/16", "C5/16", "C6/16"])
    await lift_gong()


# ---------- Complete clock ----------

async def bells():
    """Alarm, and the cuckoo: the hours, 1 for a quarter, 2 for half an hour."""
    global singing
    await bird_in()
    await lift_gong()
    last = now
    while True:
        time = now
        if mode == "Clock" and time != last:
            last = time
            singing = True
            if time == alarm:
                await ring_gong()
            if time % 90 == 0:
                quarter = time // 90 % 4
                for i in range((time // 360 + 1, 1, 2, 1)[quarter]):
                    await cuckoo()
            singing = False
        await wait(50)


async def hand_sensor():
    """Your hand changes between the clock and setting the alarm."""
    global mode, alarm
    while True:
        await wait_near(20)
        while mode == "Busy" or singing:
            await wait(10)
        old, mode = mode, "Busy"
        if old == "Clock":
            await ev3.speaker.beep(600, 200)
            await turn_hands(alarm)
            mode = "Alarm"
        else:
            await ev3.speaker.beep(900, 200)
            alarm = read_hands()
            await turn_hands(now)
            mode = "Clock"
        await wait_far(20)


def text(time):
    return "{:02d}:{:02d}".format(time // 360 + 1, time % 360 // 6)


async def show():
    while True:
        seconds = timer.time() // 1000 % 60
        ev3.screen.clear()
        ev3.screen.draw_text(30, 40, text(now) + ":{:02d}".format(seconds))
        ev3.screen.draw_text(30, 90, "Alarm " + text(
            read_hands() if mode == "Alarm" else alarm))
        await wait(500)


async def main():
    global now
    if MODE in (1, 4):
        now = await find_hands()
        await turn_hands(now)
        timer.reset()
    if MODE == 1:
        await clock()
    elif MODE == 2:
        await tricks()
    elif MODE == 3:
        await lift_gong()
        while True:
            await wait_near(10)
            await ring_gong()
    else:
        await multitask(clock(), bells(), hand_sensor(), show())


run_task(main())
