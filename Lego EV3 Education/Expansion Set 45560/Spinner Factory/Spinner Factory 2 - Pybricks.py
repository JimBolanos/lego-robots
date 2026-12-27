"""
Spinner Factory 2

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Expansion Set (45560) model.
IN TESTING: checked in a simulator, not yet run on a real robot.

Program of BRICK 2. It moves its motors when brick 1 asks, which runs
"Spinner Factory 1 - Pybricks.py". Start this program first.
Ports   A: launcher (large),  B: spin and hold the parts (medium),
        C: push the parts (medium),  S1: touch sensor

The two EV3 bricks talk over Bluetooth, with Pybricks 4.1 or newer.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import Motor, TouchSensor
from pybricks.messaging import HubNetwork
from pybricks.parameters import Color, Port
from pybricks.tools import wait

ev3 = EV3Brick()
motors = {"A": Motor(Port.A), "B": Motor(Port.B), "C": Motor(Port.C)}
touch = TouchSensor(Port.S1)
net = HubNetwork()


def do(command):
    """Commands: (name, motor, speed, extra). See the functions of brick 1."""
    name = command[0]
    motor = motors[command[1]]
    if name == "run":
        motor.run(command[2])
    elif name == "time":
        motor.run_time(command[2], command[3])
    elif name == "angle":
        motor.run_angle(command[2], command[3])
    elif name == "touch":
        motor.run(command[2])
        while touch.pressed() != command[3]:
            wait(5)
        motor.brake()
    elif name == "stop":
        motor.stop()


ev3.light.on(Color.ORANGE)
ev3.screen.print("Waiting for")
ev3.screen.print("brick 1")
while not net.is_connected():
    wait(100)
ev3.light.on(Color.GREEN)

shake = None          # command that repeats until the next one arrives
while True:
    for sender, command in net.inbox():
        shake = command if command[0] == "shake" else None
        do(command)
        net.send("done")
    if shake:
        motor = motors[shake[1]]
        motor.run_time(shake[2], shake[3])
        motor.run_time(-shake[2], shake[3])
    wait(5)
