"""
WACK3M

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) model.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: middle disk (medium),  B: left disk,  C: right disk (large),
        S1: touch sensor (start),  S4: infrared sensor
Hit each disk as soon as it pops up. After 10 disks it shows your average time.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import InfraredSensor, Motor, TouchSensor
from pybricks.parameters import Color, ImageFile, Port, Stop
from pybricks.tools import StopWatch, wait
from urandom import randint

ev3 = EV3Brick()
middle = Motor(Port.A)
left = Motor(Port.B)
right = Motor(Port.C)
touch = TouchSensor(Port.S1)
ir = InfraredSensor(Port.S4)
timer = StopWatch()

# motor, up speed, up angle, down speed, down time, hit distance, eyes
DISKS = (
    (left, 1000, 60, -400, 500, 2, ImageFile.MIDDLE_LEFT),
    (middle, 750, 170, -600, 400, 3, ImageFile.NEUTRAL),
    (right, 1000, 60, -400, 500, 3, ImageFile.MIDDLE_RIGHT),
)


def reset_disks():
    ev3.light.on(Color.RED)
    ev3.screen.draw_text(50, 50, "WACK3M")
    left.run_time(-300, 1000)
    middle.run_time(-75, 2000)
    right.run_time(-300, 1000)


def play_disk():
    """One disk pops up. Return the seconds until the hit."""
    ev3.light.on(Color.GREEN)
    ev3.screen.load_image(ImageFile.EV3_ICON)
    wait(randint(100, 3000))

    motor, up, angle, down, time, change, eyes = DISKS[randint(0, 2)]
    timer.reset()
    motor.run_angle(up, angle, then=Stop.COAST)
    ev3.screen.load_image(eyes)
    motor.run_time(down, time, then=Stop.COAST)

    start = ir.distance()             # the hammer changes the distance
    while abs(ir.distance() - start) < change:
        wait(5)
    seconds = timer.time() / 1000

    ev3.screen.load_image(ImageFile.DIZZY)
    ev3.screen.draw_text(0, 110, str(seconds))
    ev3.light.on(Color.RED)
    ev3.speaker.play_notes(["C4/16", "C5/16", "C6/16"])
    return seconds


reset_disks()
while True:
    ev3.screen.clear()
    ev3.screen.draw_text(10, 50, "Press the sensor")
    ev3.speaker.beep(600, 200)
    ev3.light.on(Color.ORANGE)
    while not touch.pressed():
        wait(10)
    ev3.speaker.beep(1000, 200)
    wait(1000)

    total = 0
    for i in range(10):
        total += play_disk()
    average = total / 10

    ev3.screen.clear()
    ev3.screen.draw_text(50, 30, "SCORE")
    ev3.screen.draw_text(50, 60, str(round(average, 3)))
    if average <= 1:
        ev3.speaker.play_notes(["C5/8", "E5/8", "G5/8", "C6/4"])      # fantastic
    else:
        ev3.speaker.play_notes(["C5/8", "E5/8"])                      # good job
    ev3.speaker.play_notes(["G4/8", "E4/8", "C4/4"])                  # game over
    ev3.light.on(Color.RED)
    wait(4000)
