"""
Turtle

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Design Engineering robot (Core Set 45544).
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   S2: gyro sensor
The turtle sleeps until you turn it. A small turn to one side makes it happy,
and a big turn to the other side makes it dizzy.

Pybricks cannot play the recorded sounds, so short beeps replace them.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import GyroSensor
from pybricks.parameters import Color, Port
from pybricks.tools import wait

ev3 = EV3Brick()
gyro = GyroSensor(Port.S2)
gyro.reset_angle(0)


def show(text):
    ev3.screen.clear()
    ev3.screen.draw_text(40, 50, text)


ev3.light.on(Color.GREEN)
show("Zzz...")
while gyro.angle() == 0:
    ev3.speaker.beep(100, 400)
    wait(400)
wait(250)

while True:
    angle = gyro.angle()
    if angle > 45:
        ev3.light.on(Color.GREEN)
        show("Awake")
    elif angle > 0:
        ev3.light.blink(Color.GREEN, [500, 500])
        show("Love")
    elif angle < -45:
        ev3.light.blink(Color.RED, [500, 500])
        show("Dizzy")
    else:
        ev3.light.on(Color.ORANGE)
        show("Awake")
    wait(1000)
