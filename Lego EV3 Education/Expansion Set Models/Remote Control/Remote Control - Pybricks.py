"""
Remote Control

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Expansion Set (45560) model.
IN TESTING: checked in a simulator, not yet run on a real robot.

Program of the REMOTE CONTROL. It moves Znap, which is another EV3 brick and
runs "Znap receiver - Pybricks.py".
Ports   A: steering (large),  D: speed (large),
        S1: gyro sensor,  S4: touch sensor (bite)
Tilt the remote control to change between forward and back.

The two EV3 bricks talk over Bluetooth, with Pybricks 4.1 or newer.
Write the Bluetooth address of Znap's brick in ZNAP. You can find it in the
settings menu of that brick. Start the program of Znap first.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import GyroSensor, Motor, TouchSensor
from pybricks.messaging import HubNetwork
from pybricks.parameters import Color, Port
from pybricks.tools import wait

ZNAP = "00:16:53:00:00:00"      # address of Znap's brick: change it

ev3 = EV3Brick()
steering = Motor(Port.A)
speed = Motor(Port.D)
gyro = GyroSensor(Port.S1)
touch = TouchSensor(Port.S4)
net = HubNetwork()

ev3.light.on(Color.ORANGE)
ev3.screen.print("Connecting...")
net.connect(ZNAP)
ev3.screen.print("Ready")
ev3.speaker.beep(659, 1000)
ev3.light.on(Color.GREEN)

steering.reset_angle(0)
speed.reset_angle(0)
gyro.reset_angle(0)
pushing = False

while True:
    # The motor pushes back when the steering goes too far
    turn = steering.angle()
    if abs(turn) > 100:
        steering.run(-100 if turn > 0 else 100)
        pushing = True
    elif pushing and abs(turn) < 99:
        steering.stop()
        pushing = False

    power = speed.angle() * 1.5
    if -15 <= power <= 15:
        power = 0
    if gyro.angle() >= -45:
        power = -power

    net.send((turn, int(power), touch.pressed()))
    wait(50)
