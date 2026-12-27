"""
EV3RSTORM 06: Search and Destroy

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: bazooka (medium),  B and C: legs (large),  S4: infrared sensor
Remote  channel 1, in beacon mode
Looks for the beacon, goes to the right place and shoots.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import InfraredSensor, Motor
from pybricks.parameters import Color, Port
from pybricks.tools import wait

ev3 = EV3Brick()
bazooka = Motor(Port.A)
left = Motor(Port.B)
right = Motor(Port.C)
ir = InfraredSensor(Port.S4)

# The place where it shoots
HEADING = -3
PROXIMITY = 70


def limit(speed):
    return max(-1000, min(1000, speed * 10))


while True:
    ev3.light.on(Color.ORANGE)
    distance, angle = ir.beacon(1)
    found = False
    if distance is None:
        left.hold()
        right.hold()
    else:
        # EV3-G measures the heading from -25 to 25, and Pybricks from -75 to 75.
        far = (distance - PROXIMITY) * 3
        turn = (round(angle / 3) - HEADING) * 4
        found = far == 0 and turn == 0
        left.run(limit(far + turn))
        right.run(limit(far - turn))
    if found:
        ev3.light.on(Color.RED)
        left.hold()
        right.hold()
        bazooka.run_angle(1500, 1080)
        for tone in (300, 250, 300, 250):          # laughs
            ev3.speaker.beep(tone, 120)
    wait(20)
