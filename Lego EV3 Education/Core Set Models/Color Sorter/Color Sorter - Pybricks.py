"""
Color Sorter

Pybricks version of the EV3 Classroom program of this LEGO MINDSTORMS Education
EV3 robot (Core Set 45544).
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: ejector (medium),  D: conveyor belt (large),
        S1: touch sensor,  S3: color sensor
Show it up to 8 colored bricks and put them in the feeder, in the same order.
Press UP to sort before there are 8. (The original uses the center button,
but in Pybricks that button stops the program.)

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import ColorSensor, Motor, TouchSensor
from pybricks.parameters import Button, Color, Port
from pybricks.tools import wait

ev3 = EV3Brick()
ejector = Motor(Port.A)
belt = Motor(Port.D)
touch = TouchSensor(Port.S1)
sensor = ColorSensor(Port.S3)

# Position of the belt and beep for each color
PLACES = {
    Color.BLUE: (10, 300),
    Color.GREEN: (132, 400),
    Color.YELLOW: (360, 500),
    Color.RED: (530, 600),
}


def belt_to_start():
    belt.run(-500)
    while not touch.pressed():
        wait(5)
    belt.brake()


def reset():
    ejector.run_time(120, 2000)
    ejector.run_angle(-450, 180)
    belt_to_start()
    wait(1000)


def scan():
    """Read up to 8 colors. UP ends before."""
    queue = []
    while len(queue) < 8:
        ev3.screen.clear()
        ev3.screen.draw_text(20, 50, "Bricks: " + str(len(queue)))
        color = sensor.color()
        while color not in PLACES:
            if Button.UP in ev3.buttons.pressed():
                return queue
            wait(10)
            color = sensor.color()
        ev3.speaker.beep(1047, 100)
        queue.append(color)
        while sensor.color() != Color.NONE:
            wait(10)
        ev3.speaker.beep(2093, 100)
        for i in range(200):
            if Button.UP in ev3.buttons.pressed():
                return queue
            wait(10)
    return queue


def sort(queue):
    ev3.screen.clear()
    ev3.screen.draw_text(20, 50, "Sorting")
    ev3.speaker.beep(800, 300)
    for color in queue:
        wait(1000)
        belt_to_start()
        place, tone = PLACES[color]
        ev3.speaker.beep(tone, 300)
        belt.run_angle(500, place)
        ejector.run_angle(450, 90)
        ejector.run_angle(-450, 90)


while True:
    reset()
    sort(scan())
