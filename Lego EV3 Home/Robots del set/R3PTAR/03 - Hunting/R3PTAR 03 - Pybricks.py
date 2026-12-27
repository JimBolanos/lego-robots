"""
R3PTAR 03: Hunting

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: turns the body (medium),  B: moves (large),  D: head (large),
        S4: infrared sensor
Goes around looking for something. When it is near, it strikes and goes back.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import InfraredSensor, Motor
from pybricks.parameters import Color, Port, Stop
from pybricks.tools import wait
from urandom import randint

ev3 = EV3Brick()
body = Motor(Port.A)
drive = Motor(Port.B)
head = Motor(Port.D)
ir = InfraredSensor(Port.S4)

head.run_time(-300, 1000)
while True:
    if ir.distance() < 30:
        ev3.light.on(Color.RED)
        body.hold()
        drive.hold()
        ev3.speaker.beep(2500, 100)
        head.run_time(1000, 1000)          # strike
        body.run(1125)
        drive.run(-750)                    # go back
        head.run_time(-300, 1000)
        wait(2000)
        body.run_time(-1125, 1000)
        wait(1000)
    else:
        ev3.light.on(Color.ORANGE)
        drive.run(750)
        body.run_time(randint(-30, 30) * 15, 200, then=Stop.COAST)
