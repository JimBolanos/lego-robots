"""
R3PTAR 04: Take Control

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: turns the body (medium),  B: moves (large),  D: head (large),
        S4: infrared sensor
Remote  channel 1: the left side moves, the right side turns,
        and the beacon button strikes
You drive R3PTAR with the remote.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import InfraredSensor, Motor
from pybricks.parameters import Button, Port
from pybricks.tools import wait

ev3 = EV3Brick()
body = Motor(Port.A)
drive = Motor(Port.B)
head = Motor(Port.D)
ir = InfraredSensor(Port.S4)


def side(motor, speed, up, down):
    if up:
        motor.run(speed)
    elif down:
        motor.run(-speed)
    else:
        motor.stop()


head.run_time(-300, 1000)
while True:
    b = ir.buttons(1)
    side(drive, 1000, Button.LEFT_UP in b, Button.LEFT_DOWN in b)
    side(body, 750, Button.RIGHT_UP in b, Button.RIGHT_DOWN in b)
    if Button.BEACON in b:
        ev3.speaker.beep(2500, 100)
        head.run_time(1000, 1000)          # strike
        head.run_time(-300, 1000)
    wait(20)
