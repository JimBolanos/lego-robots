# Mouse Droid from LEGO BOOST Star Wars Droid Commander (75253)
# Patrols by itself and opens and closes its side panels.
# IN TESTING: not run on a real droid yet.
#
# Ports: A, B wheels (inside the Move Hub) - D motor of the side panels
from pybricks.hubs import MoveHub
from pybricks.parameters import Color, Direction, Port
from pybricks.pupdevices import Motor
from pybricks.tools import wait

# Change these numbers to fit your droid.
SPEED = 400        # wheels, in degrees per second. Use -400 if it drives backwards
TURN_TIME = 700    # milliseconds for a quarter turn
PANEL_SPEED = 200  # use -200 if the panels move the wrong way
PANEL_ANGLE = 90   # degrees the panel motor turns to open

hub = MoveHub()
left = Motor(Port.A, Direction.COUNTERCLOCKWISE)
right = Motor(Port.B)
panels = Motor(Port.D)  # change to Port.C if your cable is there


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


for side in range(4):
    hub.light.on(Color.GREEN)
    drive(SPEED, SPEED, 2000)       # forward
    drive(SPEED, -SPEED, TURN_TIME)  # turn right

    hub.light.on(Color.RED)
    move_panels(PANEL_SPEED)        # open
    wait(1000)
    move_panels(-PANEL_SPEED)       # close

drive(-SPEED, -SPEED, 1000)         # back
