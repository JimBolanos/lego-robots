# Mouse Droid from LEGO BOOST Star Wars Droid Commander (75253)
# Drive it with the LEGO Powered Up remote (88010).
# IN TESTING: not run on a real droid yet.
#
# Ports: A, B wheels (inside the Move Hub) - D motor of the side panels
#
# Left + / -     forward / back
# Right + / -    turn right / turn left
# Left red       open the side panels, while you hold it
# Right red      close the side panels, while you hold it
# Green          end the program
from pybricks.hubs import MoveHub
from pybricks.parameters import Button, Color, Direction, Port
from pybricks.pupdevices import Motor, Remote
from pybricks.tools import wait

# Change these numbers to fit your droid.
SPEED = 500        # wheels, in degrees per second. Use -500 if it drives backwards
TURN = 250         # how fast it turns
PANEL_POWER = 40   # in per cent. Use -40 if the panels move the wrong way

hub = MoveHub()
left = Motor(Port.A, Direction.COUNTERCLOCKWISE)
right = Motor(Port.B)
panels = Motor(Port.D)  # change to Port.C if your cable is there

# Press the green button of the remote now: the hub waits 10 seconds for it.
hub.light.on(Color.ORANGE)
remote = Remote()
hub.light.on(Color.GREEN)

# The green button may still be down from connecting.
while Button.CENTER in remote.buttons.pressed():
    wait(10)

while True:
    pressed = remote.buttons.pressed()
    if Button.CENTER in pressed:
        break

    speed = 0
    turn = 0
    power = 0
    if Button.LEFT_PLUS in pressed:
        speed = SPEED
    elif Button.LEFT_MINUS in pressed:
        speed = -SPEED
    if Button.RIGHT_PLUS in pressed:
        turn = TURN
    elif Button.RIGHT_MINUS in pressed:
        turn = -TURN
    if Button.LEFT in pressed:
        power = PANEL_POWER
    elif Button.RIGHT in pressed:
        power = -PANEL_POWER

    left.run(speed + turn)
    right.run(speed - turn)
    panels.dc(power)
    wait(20)

left.stop()
right.stop()
panels.stop()
