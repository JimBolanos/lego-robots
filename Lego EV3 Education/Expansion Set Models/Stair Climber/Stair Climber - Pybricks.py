"""
Stair Climber

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Expansion Set (45560) model.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: front wheels (medium),  B: drive (large),  D: lift (large),
        S2: gyro sensor,  S3: touch sensor
Put the robot in front of the stairs. UP and DOWN buttons choose how many
steps to climb, RIGHT starts.
(The original uses the center button, but in Pybricks it stops the program.)

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import GyroSensor, Motor, TouchSensor
from pybricks.parameters import Button, Port
from pybricks.tools import wait

ev3 = EV3Brick()
front = Motor(Port.A)
drive = Motor(Port.B)
lift = Motor(Port.D)
gyro = GyroSensor(Port.S2)
touch = TouchSensor(Port.S3)


def show(number):
    ev3.screen.clear()
    ev3.screen.draw_text(80, 50, str(number))


def prepare_lift():
    """Move the lift to its end, and then to the starting position."""
    front.run(300)
    lift.run(-1000)
    while not touch.pressed():
        wait(5)
    front.run(-300)
    lift.run_angle(900, 7 * 360)
    front.brake()
    lift.run_angle(200, 220)


def choose_steps():
    steps = 1
    show(steps)
    while True:
        b = ev3.buttons.pressed()
        if Button.RIGHT in b:
            return steps
        if Button.UP in b:
            steps += 1
        elif Button.DOWN in b and steps > 1:
            steps -= 1
        if b:
            show(steps)
            wait(200)
        wait(10)


def climb_step():
    # Go to the step. The robot tilts when it touches it.
    front.run(-1350)
    drive.run(-1000)
    while gyro.angle() <= 7:
        wait(5)

    # Lift the robot until it is level again
    front.run(-120)
    drive.run(-300)
    lift.reset_angle(0)
    lift.run(-900)
    while not touch.pressed() and gyro.angle() >= -3:
        wait(5)
    lift.hold()

    # Move onto the step, and pull the lift up
    drive.run(-600)
    front.run(-1500)
    wait(1300)
    drive.run(-300)
    front.run(-450)
    ev3.speaker.beep(900, 200)
    lift.run_target(1000, 0)
    drive.brake()
    front.brake()
    gyro.reset_angle(0)


prepare_lift()
gyro.reset_angle(0)
steps = choose_steps()
while steps > 0:
    climb_step()
    steps -= 1
    show(steps)

# Leave the last step behind
front.run(-1350)
drive.run(-1000)
wait(2000)
front.brake()
drive.brake()
