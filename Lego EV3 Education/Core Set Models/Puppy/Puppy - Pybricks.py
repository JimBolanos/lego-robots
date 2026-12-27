"""
Puppy

Pybricks version of the EV3 Classroom program of this LEGO MINDSTORMS Education
EV3 robot (Core Set 45544).
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A and D: legs (large),  C: head (medium),
        S1: touch sensor (back),  S4: color sensor (mouth)
First move the head with UP and DOWN until it looks to the front, and press
RIGHT. Pet the puppy with the touch sensor and feed it with colored bricks.
If it sleeps, press the touch sensor and RIGHT at the same time.
(The original uses the center button, but in Pybricks that button stops the
program. The screen that shows the counters is not included.)

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import ColorSensor, Motor, TouchSensor
from pybricks.parameters import Button, Color, Port
from pybricks.tools import StopWatch, wait
from urandom import randint

ev3 = EV3Brick()
leg_a = Motor(Port.A)
leg_d = Motor(Port.D)
head = Motor(Port.C)
touch = TouchSensor(Port.S1)
mouth = ColorSensor(Port.S4)

LEGS = (leg_a, leg_d)
IDLE, SLEEP, PLAY, ANGRY, HUNGRY, BATHROOM, HAPPY, WAKE = range(8)

BARK = ((500, 80), (350, 120))
GROWL = ((110, 500),)
WHINE = ((900, 150), (700, 250))
SNIFF = ((1500, 60), (1700, 60))
CRUNCH = ((250, 60), (200, 60), (250, 60))
SNORE = ((90, 500),)

behavior = IDLE
changed = False       # the behavior has just changed
eyes = ""
touched = False
food = Color.NONE
pets = feeds = 1
pet_target = feed_target = 3

pet_clock = StopWatch()
feed_clock = StopWatch()
alone_clock = StopWatch()
blink_clock = StopWatch()
look_clock = StopWatch()
play_clock = StopWatch()
blink_time = look_time = play_time = 1000


def play(sound):
    for tone, ms in sound:
        ev3.speaker.beep(tone, ms)


def set_eyes(text):
    global eyes
    if text != eyes:
        eyes = text
        ev3.screen.clear()
        ev3.screen.draw_text(40, 50, text)


def set_behavior(new):
    global behavior, changed
    if new != behavior:
        behavior = new
        changed = True


def just_changed():
    """True only the first time after a change."""
    global changed
    before = changed
    changed = False
    return before


# Movements

def legs_time(speed, ms):
    leg_a.run_time(speed, ms, wait=False)
    leg_d.run_time(speed, ms)


def legs_angle(speed, angle):
    leg_a.run_angle(speed, angle, wait=False)
    leg_d.run_angle(speed, angle)


def sit_down():
    legs_time(100, 1000)
    wait(100)
    for leg in LEGS:
        leg.reset_angle(0)


def stand_up():
    """Lift the body fast at first, and then slowly."""
    if leg_a.angle() <= -50:
        return
    for leg in LEGS:
        leg.reset_angle(0)
        leg.run(-350)
    fast = list(LEGS)
    slow = []
    while fast or slow:
        for leg in list(fast):
            if leg.angle() < -25:
                leg.dc(-15)
                fast.remove(leg)
                slow.append(leg)
        for leg in list(slow):
            if leg.angle() < -65:
                leg.hold()
                slow.remove(leg)
        wait(5)
    wait(500)


def move_head(position):
    head.run_target(1500, position)


def adjust_head():
    ev3.screen.draw_text(20, 50, "UP / DOWN")
    ev3.light.on(Color.ORANGE)
    while True:
        pressed = ev3.buttons.pressed()
        if Button.RIGHT in pressed:
            break
        if Button.UP in pressed:
            head.run(-1500)
        elif Button.DOWN in pressed:
            head.run(1500)
        else:
            head.brake()
        wait(10)
    head.brake()
    head.reset_angle(0)
    ev3.light.on(Color.GREEN)


# Counters

def update_pets():
    """Count when somebody pets the puppy."""
    global touched, pets
    before = touched
    touched = touch.pressed()
    if not touched or before:
        return False
    pets += 1
    alone_clock.reset()
    if behavior != HUNGRY:
        set_eyes("^  ^")
        play(SNIFF)
    return True


def update_feeds():
    """Count when somebody feeds the puppy with another color."""
    global food, feeds
    color = mouth.color()
    if color in (Color.NONE, food):
        return False
    food = color
    feeds += 1
    alone_clock.reset()
    set_eyes("Yum!")
    play(CRUNCH)
    return True


def update_clocks():
    """The puppy needs more love and food as time passes."""
    global pets, feeds
    if pet_clock.time() > 10000:
        pet_clock.reset()
        pets = max(0, pets - 1)
    if feed_clock.time() > 20000:
        feed_clock.reset()
        feeds = max(0, feeds - 1)
    if alone_clock.time() > 30000:
        alone_clock.reset()
        set_behavior(SLEEP)


def update_eyes():
    """Blink, and look left and right."""
    global blink_time, look_time
    if blink_clock.time() > blink_time:
        blink_clock.reset()
        if eyes == "-  -":
            set_eyes("o  o")
            blink_time = randint(1000, 5000)
        else:
            set_eyes("-  -")
            blink_time = 250
    if look_clock.time() > look_time and eyes != "-  -":
        look_clock.reset()
        look_time = randint(1000, 10000)
        set_eyes(" o  o" if eyes == "o  o" else "o  o")


def update_behavior():
    if pets == pet_target and feeds == feed_target:
        set_behavior(HAPPY)
    if pets > pet_target and feeds < feed_target:
        set_behavior(ANGRY)
    if pets < pet_target and feeds > feed_target:
        set_behavior(BATHROOM)
    if pets == 0 and feeds > 0:
        set_behavior(PLAY)
    if feeds == 0:
        set_behavior(HUNGRY)


def reset():
    global pets, feeds, pet_target, feed_target
    pet_target = randint(3, 6)
    feed_target = randint(2, 4)
    pets = feeds = 1
    for clock in (pet_clock, feed_clock, alone_clock):
        clock.reset()
    set_behavior(IDLE)


# Behaviors

def idle():
    if just_changed():
        stand_up()
    update_eyes()
    update_behavior()
    update_pets()
    update_feeds()


def go_to_sleep():
    if just_changed():
        set_eyes("Tired")
        sit_down()
        move_head(3000)
        set_eyes("Zzz...")
    if touch.pressed() and Button.RIGHT in ev3.buttons.pressed():
        alone_clock.reset()
        set_behavior(WAKE)
        return
    play(SNORE)
    # Look at the sensors between the snores
    for i in range(50):
        if touch.pressed():
            return
        wait(10)


def wake_up():
    just_changed()
    set_eyes("Tired")
    play(WHINE)
    move_head(0)
    sit_down()
    # Stretch
    stand_up()
    legs_angle(-200, 60)
    play(WHINE)
    legs_angle(200, 60)
    wait(1000)
    stand_up()
    set_behavior(IDLE)


def act_playful():
    global play_time
    if just_changed():
        set_eyes("O  O")
        stand_up()
        play_clock.reset()
        play_time = 0
    if update_pets():
        set_behavior(IDLE)
    if play_clock.time() >= play_time:
        play(BARK)
        play_clock.reset()
        play_time = randint(4000, 8000)


def act_angry():
    global pets
    just_changed()
    set_eyes("Angry")
    play(GROWL)
    stand_up()
    wait(1500)
    play(BARK)
    pets -= 1
    set_behavior(IDLE)


def act_hungry():
    if just_changed():
        set_eyes("Hungry")
        sit_down()
        play(WHINE)
    if update_feeds():
        set_behavior(IDLE)
    if update_pets():
        set_behavior(ANGRY)


def go_to_bathroom():
    global feeds
    just_changed()
    set_eyes("Oops")
    stand_up()
    wait(100)
    leg_a.run_angle(-300, 70)      # lift one leg
    wait(800)
    ev3.speaker.beep(1200, 600)
    wait(1000)
    for i in range(3):             # shake it
        leg_a.run_angle(-300, 20)
        leg_a.run_angle(300, 20)
    leg_a.run_angle(300, 70)
    feeds = 1
    set_behavior(IDLE)


def act_happy():
    just_changed()
    set_eyes("Love")
    move_head(0)
    legs_time(100, 800)
    for i in range(3):             # bark and hop
        play(BARK)
        legs_time(-1000, 200)
        wait(300)
        legs_time(100, 300)
    wait(500)
    sit_down()
    reset()


ACTIONS = (idle, go_to_sleep, act_playful, act_angry, act_hungry,
           go_to_bathroom, act_happy, wake_up)

sit_down()
adjust_head()
set_eyes("Zzz...")
stand_up()
reset()
while True:
    update_clocks()
    ACTIONS[behavior]()
    wait(10)
