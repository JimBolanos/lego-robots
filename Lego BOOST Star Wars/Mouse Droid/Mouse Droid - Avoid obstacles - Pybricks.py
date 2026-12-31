# Mouse Droid from LEGO BOOST Star Wars Droid Commander (75253)
# Drives around and avoids obstacles with the sensor at the front.
# IN TESTING: not run on a real droid yet.
#
# Ports: A, B wheels (inside the Move Hub) - C colour and distance sensor
#        D motor of the side panels
from pybricks.hubs import MoveHub
from pybricks.parameters import Color, Direction, Port
from pybricks.pupdevices import ColorDistanceSensor, Motor
from pybricks.tools import wait

# Change these numbers to fit your droid.
SPEED = 400        # wheels, in degrees per second. Use -400 if it drives backwards
NEAR = 50          # obstacle distance, 0 (touching) to 100 (far)
TURN_TIME = 700    # milliseconds for a quarter turn
PANEL_SPEED = 200  # use -200 if the panels move the wrong way
PANEL_ANGLE = 90   # degrees the panel motor turns to open

hub = MoveHub()
left = Motor(Port.A, Direction.COUNTERCLOCKWISE)
right = Motor(Port.B)
sensor = ColorDistanceSensor(Port.C)  # swap C and D if your cables are the other way
panels = Motor(Port.D)


def drive(left_speed, right_speed, time):
    left.run(left_speed)
    right.run(right_speed)
    wait(time)
    left.stop()
    right.stop()
    wait(200)


def move_panels(speed):
    # Stops at the angle, or earlier if the panels hit their end.
    start = panels.angle()
    panels.run(speed)
    wait(200)
    while abs(panels.angle() - start) < PANEL_ANGLE and not panels.stalled():
        wait(10)
    panels.stop()


side = 1  # 1 turns to one side, -1 to the other

while True:
    # Drive until something is near.
    hub.light.on(Color.GREEN)
    left.run(SPEED)
    right.run(SPEED)
    while sensor.distance() > NEAR:
        wait(10)
    left.stop()
    right.stop()

    # Alarm: red light, open and close the panels.
    hub.light.on(Color.RED)
    move_panels(PANEL_SPEED)
    move_panels(-PANEL_SPEED)

    # Back up and turn. If the way is still blocked, keep turning.
    drive(-SPEED, -SPEED, 800)
    drive(SPEED * side, -SPEED * side, TURN_TIME)
    while sensor.distance() <= NEAR:
        drive(SPEED * side, -SPEED * side, TURN_TIME)
    side = -side  # next time, turn to the other side
