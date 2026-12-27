"""
Znap receiver

Pybricks version of the EV3-G program of this LEGO MINDSTORMS Education EV3
Expansion Set (45560) model.
IN TESTING: checked in a simulator, not yet run on a real robot.

Program of ZNAP when it is moved with the Remote Control. The other brick runs
"Remote Control - Pybricks.py". Start this program first.
Ports   A and D: drive (large),  B: mouth (medium),  S3: ultrasonic sensor
Znap also bites alone if something is closer than 35 cm.

The two EV3 bricks talk over Bluetooth, with Pybricks 4.1 or newer.

Pybricks cannot play the recorded sounds, so short beeps replace them.
To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import EV3Brick
from pybricks.ev3devices import Motor, UltrasonicSensor
from pybricks.messaging import HubNetwork
from pybricks.parameters import Color, Port
from pybricks.tools import StopWatch, multitask, run_task, wait

ev3 = EV3Brick()
left = Motor(Port.D)
right = Motor(Port.A)
mouth = Motor(Port.B)
eyes = UltrasonicSensor(Port.S3)
net = HubNetwork()
last_message = StopWatch()
bite = False


def limit(value):
    return max(-100, min(100, value))


def drive(steering, power):
    """Same as the steering block: the inner wheel is slower, or goes back."""
    steering = limit(steering)
    power = limit(power)
    inner = power * (50 - abs(steering)) / 50
    if steering >= 0:
        left.run(power * 10)
        right.run(inner * 10)
    else:
        left.run(inner * 10)
        right.run(power * 10)


async def move():
    global bite
    while True:
        for sender, message in net.inbox(latest=True):
            steering, power, bite = message
            drive(steering, power)
            last_message.reset()
        # Stop if the remote control is off or too far
        if last_message.time() > 1000:
            left.stop()
            right.stop()
            bite = False
        await wait(20)


async def biting():
    while True:
        if bite or await eyes.distance() < 350:
            mouth.run(-1500)
            await ev3.speaker.beep(150, 250)
            await mouth.run_time(1500, 1000)
            await wait(1000)
        await wait(20)


ev3.light.on(Color.ORANGE)
ev3.screen.print("Waiting for the")
ev3.screen.print("remote control")
while not net.is_connected():
    wait(100)
ev3.light.on(Color.GREEN)
ev3.speaker.beep(440, 500)
run_task(multitask(move(), biting()))
