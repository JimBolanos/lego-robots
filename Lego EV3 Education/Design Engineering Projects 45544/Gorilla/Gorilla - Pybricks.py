"""
Gorilla

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Design Engineering robot (Core Set 45544).
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A and D: arms (large),  S1: touch sensor,  S3: color sensor,
        S4: ultrasonic sensor
The gorilla sleeps until your hand is very close. Press the touch sensor and
it roars and beats its chest. Then give it something yellow to eat.

Pybricks cannot play the recorded sounds, so short beeps replace them.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import (ColorSensor, Motor, TouchSensor,
                                 UltrasonicSensor)
from pybricks.parameters import Color, Port
from pybricks.tools import wait

ev3 = EV3Brick()
arm_a = Motor(Port.A)
arm_d = Motor(Port.D)
touch = TouchSensor(Port.S1)
color = ColorSensor(Port.S3)
eyes = UltrasonicSensor(Port.S4)

# Sleep
while eyes.distance() >= 40:
    ev3.speaker.beep(100, 300)
    wait(300)
arm_a.run_angle(350, 120)

# Wait until the touch sensor is pressed and released, and roar
while not touch.pressed():
    wait(10)
while touch.pressed():
    wait(10)
ev3.speaker.beep(200, 300)
ev3.speaker.beep(120, 900)

# Beat the chest
arm_a.run_angle(-250, 100)
wait(500)
for i in range(2):
    arm_d.run_angle(250, 100)
    wait(250)
    arm_a.run_angle(250, 100, wait=False)
    arm_d.run_angle(-250, 100)
    wait(250)
    arm_a.run_angle(-250, 100)
    wait(250)
arm_d.run_angle(250, 100)

# Eat
while color.color() != Color.YELLOW:
    wait(10)
arm_d.run_angle(-250, 100)
for i in range(3):
    ev3.speaker.beep(300, 80)
    wait(80)
wait(1000)
for i in range(2):
    arm_a.run_angle(350, 120)
    wait(250)
    arm_a.run_angle(-250, 120)
    wait(250)
