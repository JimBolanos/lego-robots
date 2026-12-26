"""
RAC3 TRUCK

Pybricks version of the EV3-G programs of this LEGO MINDSTORMS EV3 (31313) model.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: steering (medium),  B and C: drive (large),  S4: infrared sensor
MODE    1 = remote control (channel 1),  2 = drives alone,  3 = tutorial

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import InfraredSensor, Motor
from pybricks.parameters import Button, Port
from pybricks.tools import wait

MODE = 1

ev3 = EV3Brick()
steer = Motor(Port.A)
left = Motor(Port.B)
right = Motor(Port.C)
ir = InfraredSensor(Port.S4)

# Steering angles
LEFT, CENTER, RIGHT = -65, 0, 65


def drive(speed_b, speed_c):
    left.run(speed_b)
    right.run(speed_c)


def coast():
    left.stop()
    right.stop()


def turn_wheels(angle, wait=True):
    steer.run_target(300, angle, wait=wait)


def find_center():
    """Turn the wheels to one side until they stop, then go back to the middle."""
    steer.run(450)
    wait(1500)
    steer.run_angle(750, -120)
    steer.reset_angle(0)


def remote_control():
    while True:
        b = ir.buttons(1)
        forward = Button.LEFT_UP in b
        back = Button.LEFT_DOWN in b
        # Right side of the remote: same as the left side, but turning right
        forward_right = Button.RIGHT_UP in b
        back_right = Button.RIGHT_DOWN in b

        if forward and forward_right:
            drive(-800, -800)
            turn_wheels(CENTER, False)
        elif back and back_right:
            drive(800, 800)
            turn_wheels(CENTER, False)
        elif forward:
            drive(-600, -1000)
            turn_wheels(LEFT, False)
        elif forward_right:
            drive(-1000, -600)
            turn_wheels(RIGHT, False)
        elif back:
            drive(600, 1000)
            turn_wheels(LEFT, False)
        elif back_right:
            drive(1000, 600)
            turn_wheels(RIGHT, False)
        else:
            coast()
            turn_wheels(CENTER, False)
        wait(20)


def autonomous():
    while True:
        drive(-800, -800)
        while ir.distance() >= 30:
            wait(10)
        coast()

        # Something is near: go back turning, and leave in another direction
        turn_wheels(LEFT)
        ev3.speaker.beep(800, 200)
        drive(600, 1000)
        wait(2000)
        turn_wheels(RIGHT)
        drive(-1000, -600)
        wait(2000)
        turn_wheels(CENTER)


def tutorial():
    left.run_angle(-800, 5 * 360, wait=False)
    right.run_angle(-800, 5 * 360)
    wait(1000)
    turn_wheels(RIGHT)
    left.run_time(-1000, 1000, wait=False)
    right.run_time(-600, 1000)
    wait(1000)
    turn_wheels(CENTER)
    left.run_angle(-800, 5 * 360, wait=False)
    right.run_angle(-800, 5 * 360)


find_center()
if MODE == 1:
    remote_control()
elif MODE == 2:
    autonomous()
else:
    tutorial()
