"""
EV3RSTORM 04: Attack on Sight

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: weapon (medium),  B and C: legs (large),
        S4: infrared sensor
Skates until it finds something near, and then attacks.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import InfraredSensor, Motor
from pybricks.parameters import Color, Port
from pybricks.tools import StopWatch, wait

ev3 = EV3Brick()
blades = Motor(Port.A)
left = Motor(Port.B)
right = Motor(Port.C)
ir = InfraredSensor(Port.S4)
clock = StopWatch()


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



def skate(power):
    # Pushes with one side and then with the other, 1.5 seconds each.
    if clock.time() % 3000 < 1500:
        left.run(power / 2)
        right.run(power)
    else:
        left.run(power)
        right.run(power / 2)


while True:
    if ir.distance() < 25:
        left.hold()
        right.hold()
        ev3.light.on(Color.RED)
        ev3.speaker.beep(500, 200)
        ev3.speaker.beep(700, 200)
        for i in range(4):               # alarm
            ev3.speaker.beep(1000, 100)
            ev3.speaker.beep(600, 100)
        blades.run(1500)
        drive(1000, 800, 360)
        blades.run(-1500)
        drive(-1000, -800, 360)
        blades.hold()
        drive(1000, -1000, 720)
        drive(0, 1000, 360)
    else:
        ev3.light.on(Color.GREEN)
        skate(1000)
    wait(20)
