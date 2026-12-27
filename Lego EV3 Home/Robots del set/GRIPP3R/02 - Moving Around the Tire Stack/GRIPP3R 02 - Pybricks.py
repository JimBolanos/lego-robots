"""
GRIPP3R 02: Moving Around the Tire Stack

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: gripper (medium),  B and C: drive (large)
Goes to the tires, takes one, turns around and leaves it.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import Motor
from pybricks.parameters import Port
from pybricks.tools import wait

ev3 = EV3Brick()
grip = Motor(Port.A)
left = Motor(Port.B)
right = Motor(Port.C)


def drive(left_speed, right_speed, degrees):
    # The faster wheel turns the given degrees.
    top = max(abs(left_speed), abs(right_speed))
    if left_speed:
        left.run_angle(left_speed, degrees * abs(left_speed) / top, wait=(right_speed == 0))
    else:
        left.hold()
    if right_speed:
        right.run_angle(right_speed, degrees * abs(right_speed) / top)
    else:
        right.hold()


grip.run_time(-1125, 1000)      # open
drive(750, 750, 1080)
ev3.speaker.beep(300, 100)
grip.run_time(1500, 1000)       # close
drive(750, -750, 850)
drive(750, 750, 1080)
grip.run(-1125)                 # open
ev3.speaker.beep(800, 300)
