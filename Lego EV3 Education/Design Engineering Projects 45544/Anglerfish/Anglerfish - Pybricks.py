"""
Anglerfish

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Design Engineering robot (Core Set 45544).
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: mouth (medium),  S2: color sensor,  S3: ultrasonic sensor,
        S4: gyro sensor
Hold the fish and swim it gently with your hands. Show it a red square and it
opens its mouth. Put the food in and it eats. If it stops moving, it faints.

Pybricks cannot play the recorded sounds, so short beeps replace them.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import (ColorSensor, GyroSensor, Motor,
                                 UltrasonicSensor)
from pybricks.parameters import Color, Port
from pybricks.tools import wait

ev3 = EV3Brick()
mouth = Motor(Port.A)
color = ColorSensor(Port.S2)
inside = UltrasonicSensor(Port.S3)
gyro = GyroSensor(Port.S4)

while True:
    wait(1000)
    if color.color() == Color.RED:
        ev3.light.on(Color.GREEN)
        mouth.run_time(-750, 1000)
        while inside.distance() >= 40:
            wait(10)
        mouth.run_time(750, 1000)
        for i in range(3):
            ev3.speaker.beep(300, 80)
            wait(80)
        wait(1000)
    else:
        ev3.light.blink(Color.ORANGE, [500, 500])
    if gyro.speed() == 0:
        break

ev3.screen.draw_text(40, 50, "X   X")
ev3.light.on(Color.RED)
ev3.speaker.beep(500, 200)
wait(1000)
ev3.light.off()
