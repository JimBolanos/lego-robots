"""
SPIK3R 01: Lightning Tail

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   D: tail (large)
Shoots with its tail.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import Motor
from pybricks.parameters import Port

ev3 = EV3Brick()
tail = Motor(Port.D)

tail.run_time(400, 1000)
tail.run_angle(-750, 220)
ev3.speaker.beep(1200, 100)
tail.run_time(-1000, 1000)      # shoot
tail.run_time(400, 1000)
