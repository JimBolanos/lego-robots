"""
EV3GAME

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) model.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: grip (medium),  B and C: turn the cups (large),
        S1: touch sensor,  S4: infrared sensor
The robot shuffles 3 cups. Find the one with the ball!
Remote  channel 1: left up / left down choose the level (1 to 4) and the cup.
        Press the touch sensor to accept.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import InfraredSensor, Motor, TouchSensor
from pybricks.parameters import Button, Color, Port
from pybricks.tools import StopWatch, wait
from urandom import randint

HOLD = 60             # extra angle to hold a cup
GAME_TIME = 15000     # the shuffle takes 15 seconds

ev3 = EV3Brick()
grip = Motor(Port.A)
motor_b = Motor(Port.B)
motor_c = Motor(Port.C)
touch = TouchSensor(Port.S1)
ir = InfraredSensor(Port.S4)

# The 4 moves: the motor that changes two cups, the other motor, and the direction.
# Motor B changes cups 1 and 2. Motor C changes cups 2 and 3.
MOVES = {1: (motor_b, motor_c, 1), 2: (motor_b, motor_c, -1),
         3: (motor_c, motor_b, 1), 4: (motor_c, motor_b, -1)}

position = {"b": 0, "c": 0}           # extra angle of each motor now
ball = 2                              # cup with the ball
level = 1
choice = 2


def key(motor):
    return "b" if motor is motor_b else "c"


def close_grip():
    """Close until it stops, and open a little."""
    grip.run(-150)
    wait(500)
    while abs(grip.speed()) > 5:
        wait(10)
    grip.run_angle(150, 30)


def go_home(motor, speed):
    motor.run_angle(speed, -position[key(motor)])
    position[key(motor)] = 0


def move_cups(move, speed):
    global ball
    motor, other, direction = MOVES[move]
    go_home(other, speed)             # out of the way first
    motor.run_angle(speed, direction * (180 + HOLD) - position[key(motor)])
    position[key(motor)] = direction * HOLD

    pair = (1, 2) if motor is motor_b else (2, 3)
    if ball in pair:
        ball = pair[0] + pair[1] - ball


def select(title, value, last):
    """Change a number with the remote until the touch sensor is pressed."""
    ev3.light.on(Color.ORANGE)
    while not touch.pressed():
        ev3.screen.clear()
        ev3.screen.draw_text(60, 20, title)
        ev3.screen.draw_text(80, 50, str(value))
        for i in range(last):
            ev3.screen.draw_circle(40 + 30 * i, 95, 10, fill=i + 1 == value)
        b = ir.buttons(1)
        if Button.LEFT_UP in b and value < last:
            value += 1
        elif Button.LEFT_DOWN in b and value > 1:
            value -= 1
        while ir.buttons(1):
            wait(10)
        wait(50)
    while touch.pressed():
        wait(10)
    ev3.light.off()
    return value


ev3.light.on(Color.RED)
close_grip()

while True:
    ball = 2
    level = select("LEVEL", level, 4)

    ev3.light.on(Color.GREEN)
    timer = StopWatch()
    while timer.time() < GAME_TIME:
        move_cups(randint(1, 4), level * 100)
    go_home(motor_b, 100)
    go_home(motor_c, 100)
    ev3.light.off()

    won = False
    while not won:
        choice = select("CUP", choice, 3)
        # Bring the cup to the center and open it
        if choice == 1:
            move_cups(1, 100)
        elif choice == 3:
            move_cups(3, 100)
        go_home(motor_b, 100)
        go_home(motor_c, 100)
        grip.run_angle(150, 220)

        won = ball == 2
        if won:
            ev3.light.on(Color.GREEN)
            ev3.speaker.play_notes(["C5/8", "E5/8", "G5/8", "C6/4"])
        else:
            ev3.light.on(Color.RED)
            ev3.speaker.play_notes(["E4/8", "C4/4"])
        wait(2000)
        close_grip()
