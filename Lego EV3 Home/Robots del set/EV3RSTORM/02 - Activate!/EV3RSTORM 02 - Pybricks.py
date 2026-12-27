"""
EV3RSTORM 02: Activate!

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   B and C: legs (large),  S1: touch sensor
Sleeps until you press the touch sensor. Press it again to say goodbye.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import Motor, TouchSensor
from pybricks.parameters import Color, Port
from pybricks.tools import StopWatch, wait

ev3 = EV3Brick()
left = Motor(Port.B)
right = Motor(Port.C)
touch = TouchSensor(Port.S1)


def show(text):
    ev3.screen.clear()
    ev3.screen.draw_text(40, 50, text)



def drive(left_speed, right_speed, degrees):
    # The faster wheel turns the given degrees.
    top = max(abs(left_speed), abs(right_speed))
    if left_speed:
        left.run_angle(left_speed, degrees * abs(left_speed) / top, wait=(right_speed == 0))
    else:
        left.hold()
    if right_speed:
        right.run_angle(right_speed, degrees * abs(right_speed) / top)
    else:
        right.hold()


def bump(sleeping):
    # Waits until the sensor is pressed and released.
    clock = StopWatch()
    pressed = False
    while True:
        now = touch.pressed()
        if pressed and not now:
            return
        pressed = now
        if sleeping and clock.time() > 2000:
            ev3.speaker.beep(100, 100)       # snores
            clock.reset()
        wait(10)


while True:
    show("-   -")
    ev3.light.on(Color.ORANGE)
    bump(True)
    show("O   -")
    ev3.speaker.beep(600, 150)
    ev3.speaker.beep(900, 150)
    show("O   O")
    ev3.light.on(Color.GREEN)
    drive(750, -750, 360)
    drive(-750, 750, 360)
    bump(False)
    show("=   =")
    ev3.speaker.beep(500, 150)
    ev3.speaker.beep(300, 300)
