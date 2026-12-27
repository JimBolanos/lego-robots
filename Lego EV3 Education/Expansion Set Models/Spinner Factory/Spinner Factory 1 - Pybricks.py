"""
Spinner Factory 1

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Expansion Set (45560) model.
IN TESTING: checked in a simulator, not yet run on a real robot.

Program of BRICK 1, the main one. Brick 2 runs
"Spinner Factory 2 - Pybricks.py".
Ports   A: arm (large),  B and D: drive (large),  S1: touch sensor,
        S2: color sensor of the track,  S3: color sensor to choose the parts
Show up to 4 colors to the sensor of S3 (blue, green, yellow or red). Press the
touch sensor to finish sooner. The factory builds the spinner and launches it.

The two EV3 bricks talk over Bluetooth, with Pybricks 4.1 or newer.
(The original joins them with a USB cable, which Pybricks does not support.)
Write the Bluetooth address of brick 2 in BRICK_2. You can find it in the
settings menu of that brick. Start the program of brick 2 first.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import ColorSensor, Motor, TouchSensor
from pybricks.messaging import HubNetwork
from pybricks.parameters import Color, Port
from pybricks.tools import wait

BRICK_2 = "00:16:53:00:00:00"   # address of brick 2: change it

ev3 = EV3Brick()
arm = Motor(Port.A)
left = Motor(Port.B)
right = Motor(Port.D)
touch = TouchSensor(Port.S1)
track = ColorSensor(Port.S2)
scanner = ColorSensor(Port.S3)
net = HubNetwork()

# Color of each part, its name, and angle to drive near it from home
PARTS = (
    (Color.YELLOW, "YELLOW", 0), (Color.BLUE, "BLUE", 280),
    (Color.GREEN, "GREEN", 580), (Color.RED, "RED", 850),
)


def part(color):
    """Number of the part with this color, or None."""
    for i in range(len(PARTS)):
        if color == PARTS[i][0]:
            return i
    return None


def brick2(*command):
    """Send a command to brick 2 and wait until it finishes."""
    net.send(command)
    while not net.inbox():
        wait(5)


def drive(speed, angle=None):
    """Drive this angle, or without end if there is no angle."""
    if angle is None:
        left.run(speed)
        right.run(speed)
    else:
        left.run_angle(speed, angle, wait=False)
        right.run_angle(speed, angle)


def stop():
    left.brake()
    right.brake()


def reset_launcher():
    brick2("touch", "A", 100, False)
    brick2("touch", "A", -100, True)
    brick2("time", "A", -100, 300)
    arm.reset_angle(0)


def arm_up():
    """Move the arm until it stops, and go back a little."""
    arm.run(-200)
    wait(300)
    still = 0
    while still < 200:
        still = still + 10 if abs(arm.speed()) < 5 else 0
        wait(10)
    arm.run_angle(500, 20)
    wait(300)
    arm.stop()


def find_track():
    """Move back until the track sensor has passed a color."""
    drive(-200, 80)
    start = left.angle()
    drive(-150)
    while left.angle() - start >= -180 and part(track.color()) is None:
        wait(5)
    while part(track.color()) is not None:
        wait(5)
    ev3.speaker.beep(1100, 100)
    stop()


def go_home():
    """Yellow is the first color of the track. Home is just before it."""
    drive(150)
    while part(track.color()) is None:
        wait(5)
    stop()
    ev3.speaker.beep(2200, 100)
    wait(300)
    seen = part(track.color())
    if seen:
        drive(350, (0, 250, 540, 840)[seen])
    drive(150)
    wait(200)
    if seen != 0:
        while track.color() != Color.YELLOW:
            wait(5)
    ev3.speaker.beep(2200, 100)
    while part(track.color()) is not None:
        wait(5)
    drive(50, 20)
    ev3.speaker.beep(4400, 100)


def go_to(number):
    """Stop next to the parts of this color."""
    color, name, angle = PARTS[number]
    if angle:
        drive(-350, angle)
    drive(-150)
    while track.color() != color:
        wait(5)
    stop()
    ev3.speaker.beep(1100, 100)
    drive(-50)
    while part(track.color()) is not None:
        wait(5)
    stop()
    ev3.speaker.beep(2200, 100)
    drive(-300, 190)


def grab():
    brick2("time", "B", 750, 600)
    arm.run_angle(300, 470)
    brick2("time", "B", -1500, 700)
    brick2("run", "B", -150)
    arm.run_angle(-700, 460)
    arm.run_time(-100, 200)


def drop():
    arm.run_angle(300, 200)
    brick2("time", "C", 75, 300)
    brick2("time", "B", 1500, 500)
    arm.run_angle(-400, 195)
    arm.run_time(-100, 800)


def launch():
    brick2("time", "C", 750, 400)
    brick2("time", "C", -750, 500)
    wait(1000)
    brick2("touch", "A", 100, False)
    brick2("touch", "A", -100, True)
    brick2("time", "A", -100, 500)
    wait(1000)
    brick2("angle", "A", 100, 200)
    wait(1000)
    ev3.speaker.beep(900, 200)
    arm.run_angle(900, 60)

    # Shake the launcher while the arm goes down slowly
    brick2("shake", "B", 150, 200)
    wait(500)
    arm.run_angle(30, 100)
    wait(5000)

    # Spin faster and faster, and let go
    for i in range(11):
        brick2("run", "B", -150 * i)
        wait(400)
    wait(1000)
    arm.run(-1000)
    wait(400)
    arm.stop()
    brick2("time", "A", 1000, 1000)
    wait(300)
    brick2("stop", "B")
    wait(1000)
    reset_launcher()
    wait(1000)
    arm.run_time(-100, 1000)


def show(*lines):
    ev3.screen.clear()
    for i, line in enumerate(lines):
        ev3.screen.draw_text(20, 30 + 30 * i, line)


def scan():
    """Read up to 4 colors."""
    chosen = []
    while len(chosen) < 4:
        show("Show a color", "Parts: " + str(len(chosen)))
        number = None
        while number is None:
            if touch.pressed():
                return chosen
            number = part(scanner.color())
            wait(5)
        chosen.append(number)
        ev3.speaker.beep(1000, 100)
        while part(scanner.color()) is not None:
            wait(5)
        ev3.speaker.beep(2000, 100)
    return chosen


show("Connecting...")
net.connect(BRICK_2)
show("Getting ready")
reset_launcher()
arm_up()
brick2("time", "C", -1050, 1000)
brick2("time", "C", 1050, 1000)
wait(200)
brick2("stop", "C")
find_track()
go_home()

chosen = scan()
show("Parts: " + str(len(chosen)))
wait(2000)
ev3.speaker.beep(900, 200)
for number in chosen:
    show(PARTS[number][1])
    go_to(number)
    grab()
    go_home()
    drop()
if chosen:
    launch()
