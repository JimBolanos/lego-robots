# Gonk Droid from LEGO BOOST Star Wars Droid Commander (75253)
# Walks until something is in front, and waits. If it does not move away,
# Gonk walks back a little and tries again.
# IN TESTING: not run on a real droid yet.
#
# Port C: colour and distance sensor, at the front
# Port D: external motor, moves both legs. One motor for both, so Gonk cannot turn.
from pybricks.hubs import MoveHub
from pybricks.parameters import Color, Port
from pybricks.pupdevices import ColorDistanceSensor, Motor
from pybricks.tools import wait

# Change these numbers to fit your droid.
SPEED = 300       # in degrees per second. Slower if it falls, -300 if it walks backwards
NEAR = 50         # obstacle distance, 0 (touching) to 100 (far)
PATIENCE = 5000   # milliseconds it waits before it walks back
BACK_TIME = 3000  # milliseconds it walks back

hub = MoveHub()
legs = Motor(Port.D)
sensor = ColorDistanceSensor(Port.C)

while True:
    # Walk until something is near.
    hub.light.on(Color.GREEN)
    legs.run(SPEED)
    while sensor.distance() > NEAR:
        wait(10)
    legs.stop()

    # Wait for it to move away.
    hub.light.on(Color.RED)
    waited = 0
    while sensor.distance() <= NEAR and waited < PATIENCE:
        wait(100)
        waited += 100

    # Still there: walk back.
    if sensor.distance() <= NEAR:
        hub.light.on(Color.ORANGE)
        legs.run(-SPEED)
        wait(BACK_TIME)
        legs.stop()
    wait(500)
