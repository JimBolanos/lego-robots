# Gonk Droid from LEGO BOOST Star Wars Droid Commander (75253)
# Drive it with the LEGO Powered Up remote (88010).
# IN TESTING: not run on a real droid yet.
#
# Port D: external motor, moves both legs. One motor for both, so Gonk cannot turn.
# Ports A, B: motors inside the Move Hub. We think they move the arms: check yours.
#
# Left + / -          walk forward / back
# Right + / -         motor A, one way / the other, while you hold it
# Left / right red    motor B, one way / the other, while you hold it
# Green               end the program
from pybricks.hubs import MoveHub
from pybricks.parameters import Button, Color, Port
from pybricks.pupdevices import Motor, Remote
from pybricks.tools import wait

# Change these numbers to fit your droid.
SPEED = 300     # legs, in degrees per second. Use -300 if it walks backwards
ARM_POWER = 40  # in per cent

hub = MoveHub()
legs = Motor(Port.D)
arm_a = Motor(Port.A)
arm_b = Motor(Port.B)

# Press the green button of the remote now: the hub waits 10 seconds for it.
hub.light.on(Color.ORANGE)
remote = Remote()
hub.light.on(Color.GREEN)

# The green button may still be down from connecting.
while Button.CENTER in remote.buttons.pressed():
    wait(10)


def choose(pressed, plus, minus, value):
    if plus in pressed:
        return value
    if minus in pressed:
        return -value
    return 0


while True:
    pressed = remote.buttons.pressed()
    if Button.CENTER in pressed:
        break
    legs.run(choose(pressed, Button.LEFT_PLUS, Button.LEFT_MINUS, SPEED))
    arm_a.dc(choose(pressed, Button.RIGHT_PLUS, Button.RIGHT_MINUS, ARM_POWER))
    arm_b.dc(choose(pressed, Button.LEFT, Button.RIGHT, ARM_POWER))
    wait(20)

legs.stop()
arm_a.stop()
arm_b.stop()
