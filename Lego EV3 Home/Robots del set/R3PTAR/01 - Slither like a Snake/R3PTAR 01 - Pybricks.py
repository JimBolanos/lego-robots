"""
R3PTAR 01: Slither like a Snake

Pybricks version of the EV3-G program of this LEGO MINDSTORMS EV3 (31313) mission.
IN TESTING: checked in a simulator, not yet run on a real robot.

Ports   A: turns the body (medium),  B: moves (large)
Moves like a snake, from one side to the other.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.ev3devices import Motor
from pybricks.parameters import Port, Stop

body = Motor(Port.A)
drive = Motor(Port.B)

drive.run(750)
for i in range(3):
    body.run_time(150, 1000, then=Stop.COAST)
    body.run_time(-150, 1000, then=Stop.COAST)
