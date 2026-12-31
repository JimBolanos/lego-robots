# Gonk Droid from LEGO BOOST Star Wars Droid Commander (75253)
# Walks forward, rests and walks back, three times.
# IN TESTING: not run on a real droid yet.
#
# Port D: external motor, moves both legs. One motor for both, so Gonk cannot turn.
from pybricks.hubs import MoveHub
from pybricks.parameters import Color, Port
from pybricks.pupdevices import Motor
from pybricks.tools import wait

# Change these numbers to fit your droid.
SPEED = 300       # in degrees per second. Slower if it falls, -300 if it walks backwards
WALK_TIME = 5000  # milliseconds

hub = MoveHub()
legs = Motor(Port.D)


def walk(speed, time):
    legs.run(speed)
    wait(time)
    legs.stop()


for lap in range(3):
    hub.light.on(Color.GREEN)
    walk(SPEED, WALK_TIME)

    # Rest, with a blinking light.
    for blink in range(4):
        hub.light.on(Color.ORANGE)
        wait(250)
        hub.light.off()
        wait(250)

    hub.light.on(Color.BLUE)
    walk(-SPEED, WALK_TIME)
    wait(1000)
