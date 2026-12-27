"""
GRIPP3R 01: Grasping It

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: gripper (medium)
Opens, closes and opens the gripper.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import Motor
from pybricks.parameters import Port
from pybricks.tools import wait

ev3 = EV3Brick()
grip = Motor(Port.A)

grip.run_time(-1125, 1000)      # open
ev3.speaker.beep(300, 100)
grip.run_time(1125, 1000)       # close
wait(1000)
ev3.speaker.beep(800, 100)
grip.run_time(-1125, 1000)      # open
