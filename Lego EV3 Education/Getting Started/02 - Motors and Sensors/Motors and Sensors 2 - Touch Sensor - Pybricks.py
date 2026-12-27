"""
Motors and Sensors 2: Touch Sensor

Pybricks version of the EV3 Classroom program of this LEGO MINDSTORMS Education
EV3 lesson (Core Set 45544).
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   D: large motor,  S1: touch sensor
The motor turns once each time you press the touch sensor.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.ev3devices import Motor, TouchSensor
from pybricks.parameters import Port
from pybricks.tools import wait

motor = Motor(Port.D)
touch = TouchSensor(Port.S1)

while True:
    while not touch.pressed():
        wait(10)
    motor.run_angle(500, 360)
    while touch.pressed():
        wait(10)
