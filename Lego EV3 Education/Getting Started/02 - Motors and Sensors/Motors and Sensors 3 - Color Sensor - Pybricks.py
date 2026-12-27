"""
Motors and Sensors 3: Color Sensor

Pybricks version of the EV3 Classroom program of this LEGO MINDSTORMS Education
EV3 lesson (Core Set 45544).
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   D: large motor,  S4: color sensor
The motor turns once each time the color sensor sees something green.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.ev3devices import ColorSensor, Motor
from pybricks.parameters import Color, Port
from pybricks.tools import wait

motor = Motor(Port.D)
color = ColorSensor(Port.S4)

while True:
    while color.color() != Color.GREEN:
        wait(10)
    motor.run_angle(500, 360)
    while color.color() == Color.GREEN:
        wait(10)
