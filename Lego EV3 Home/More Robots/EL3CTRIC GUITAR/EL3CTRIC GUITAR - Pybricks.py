"""
EL3CTRIC GUITAR

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) model.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   D: tremolo lever (medium),  S1: touch sensor (the string),
        S4: infrared sensor (position of the slider)
Move the slider to choose a note of the pentatonic scale and strike the axle.
The lever changes the pitch.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import InfraredSensor, Motor, TouchSensor
from pybricks.parameters import Port, Stop
from pybricks.tools import wait

NOTES = (1318, 1174, 987, 880, 783, 659, 587, 493, 440, 392, 329, 293)

ev3 = EV3Brick()
lever = Motor(Port.D)
string = TouchSensor(Port.S1)
ir = InfraredSensor(Port.S4)


def reset_lever():
    lever.run_time(75, 1000, then=Stop.COAST)
    lever.run_angle(75, -30)
    wait(100)
    lever.reset_angle(0)
    lever.stop()


def read_lever():
    angle = lever.angle()
    return 0 if -4 <= angle <= 4 else angle


def read_fret():
    """Each note is 5 units of the infrared sensor."""
    distance = 0
    for i in range(4):
        distance += ir.distance()
        wait(5)
    fret = int(distance / 4 / 5)
    return fret if fret < len(NOTES) else 0


ev3.screen.draw_text(20, 40, "EL3CTRIC")
ev3.screen.draw_text(20, 65, "GUITAR")
reset_lever()

while True:
    fret = read_fret()
    if not string.pressed():
        ev3.speaker.beep(max(64, NOTES[fret] - 11 * read_lever()), 100)
