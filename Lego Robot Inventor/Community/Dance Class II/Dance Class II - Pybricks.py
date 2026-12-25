"""
Dance Class II

Pybricks version of the LEGO MINDSTORMS Robot Inventor (51515) program.
Translated automatically from the original word blocks. TEST VERSION: checked in a
simulator, not yet on a real robot.

Ports   A: color sensor

Uses the radio to talk to other hubs that run a program with the same signals.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import InventorHub
from pybricks.parameters import Axis, Color, Port, Side
from pybricks.pupdevices import ColorSensor
from pybricks.tools import Matrix, StopWatch, multitask, run_task, wait
from urandom import randint

RADIO_CHANNEL = 51    # must be the same on all the hubs
SIGNALS = ["dance move", "score"]
try:
    from pybricks.messaging import BLERadio    # Pybricks 4.0 or newer
    hub = InventorHub()
    radio = BLERadio(broadcast_channel=RADIO_CHANNEL, observe_channels=[RADIO_CHANNEL])
except ImportError:
    hub = InventorHub(broadcast_channel=RADIO_CHANNEL, observe_channels=[RADIO_CHANNEL])
    radio = hub.ble
PORTS = {"A": Port.A}

# ---------- Helpers that work like the LEGO blocks ----------


def num(value):
    """Convert text to a number the way word blocks do."""
    if isinstance(value, str):
        try:
            value = float(value)
        except ValueError:
            return 0
        return int(value) if value == int(value) else value
    return value


def text(value):
    """Convert a value to text the way word blocks do."""
    if isinstance(value, float) and value == int(value):
        value = int(value)
    return str(value)


def same(a, b):
    """Compare numbers as numbers and anything else as text."""
    try:
        return float(a) == float(b)
    except ValueError:
        return text(a).lower() == text(b).lower()


async def wait_until(condition):
    await wait(10)
    while not condition():
        await wait(5)


async def seconds(time):
    await wait(max(1, round(time * 1000)))


animation = None       # frames, time per frame, loop
animation_job = 0
animation_busy = False
brightness = 100


def picture(digits):
    digits = text(digits) + "0" * 25
    return Matrix([[int(digits[5 * r + c]) * brightness / 9 for c in range(5)] for r in range(5)])


def show(digits):
    """Show a picture: 25 digits, 0 = off and 9 = brightest."""
    global animation_job, animation
    animation_job += 1
    animation = None
    hub.display.icon(picture(digits))


async def show_for(digits, time):
    show(digits)
    await seconds(time)
    display_off()


def display_off():
    global animation_job, animation
    animation_job += 1
    animation = None
    hub.display.off()


async def write(value):
    global animation_job, animation
    animation_job += 1
    animation = None
    job = animation_job
    value = text(value)
    for char in value:
        if job != animation_job:
            return
        hub.display.char(char if " " <= char <= "~" else "?")
        await wait(450 if len(value) > 1 else 50)
        if len(value) > 1:
            hub.display.off()
            await wait(50)


LIGHT_COLORS = {
    1: Color.MAGENTA, 3: Color.BLUE, 4: Color.CYAN, 5: Color.GREEN,
    7: Color.YELLOW, 9: Color.RED, 10: Color.WHITE}


def center_light(color):
    if color in LIGHT_COLORS:
        hub.light.on(LIGHT_COLORS[color])
    else:
        hub.light.off()


sensor_values = {}      # last value of each sensor, updated in the background
COLORS = [
    (Color.BLACK, 0), (Color.MAGENTA, 1), (Color.BLUE, 3), (Color.CYAN, 4),
    (Color.GREEN, 5), (Color.YELLOW, 7), (Color.RED, 9), (Color.WHITE, 10)]


async def color_task(port_name, read_color, read_reflection):
    keys = [k + port_name for k, on in (("color ", read_color), ("reflection ", read_reflection)) if on]
    for key in keys:
        sensor_values[key] = None
    try:
        sensor = ColorSensor(PORTS[port_name])
    except OSError:
        print("No color sensor on port", port_name)
        for key in keys:
            sensor_values[key] = -1 if key[0] == "c" else 0
        return
    sensor.detectable_colors([c for c, _ in COLORS] + [Color.NONE])
    while True:
        if read_color:
            seen = await sensor.color()
            number = -1
            for c, n in COLORS:
                if c == seen:
                    number = n
            sensor_values["color " + port_name] = number
        if read_reflection:
            sensor_values["reflection " + port_name] = await sensor.reflection()
        await wait(5)


def color(port):
    """Number of the color seen by the sensor, -1 if none."""
    return sensor_values["color " + port]


def reflection(port):
    return sensor_values["reflection " + port]


# Hub tilt with the signs of the LEGO app. If your robot reacts the wrong way
# around, change the sign here.


def rate_x():
    return -hub.imu.angular_velocity(Axis.Y)


def rate_y():
    return hub.imu.angular_velocity(Axis.X)


def side_up(side):
    return hub.imu.up() == side


radio_id = randint(1, 30000)
radio_sent = 0
radio_queue = []
radio_seen = {}
signals = {}           # signal: last value received
signal_count = {}      # signal: times received


async def radio_task():
    """Exchanges signals with the other hubs."""
    clock = StopWatch()
    active = False
    while True:
        if radio_queue and (not active or clock.time() > 120):
            await radio.broadcast(radio_queue.pop(0))
            clock.reset()
            active = True
        elif active and clock.time() > 1500:
            await radio.broadcast(None)
            active = False
        data = radio.observe(RADIO_CHANNEL)
        if isinstance(data, (tuple, list)) and len(data) == 4:
            sender, number, signal, value = data
            if sender != radio_id and radio_seen.get(sender) != number and 0 <= signal < len(SIGNALS):
                radio_seen[sender] = number
                signal = SIGNALS[signal]
                signals[signal] = value
                signal_count[signal] = signal_count.get(signal, 0) + 1
        await wait(20)


def send_signal(signal, value):
    global radio_sent
    radio_sent += 1
    if isinstance(value, str):
        value = value[:12]
    signal = SIGNALS.index(signal)
    for i, waiting in enumerate(radio_queue):
        if waiting[2] == signal:       # not sent yet: send the newest value
            radio_queue.pop(i)
            break
    radio_queue.append((radio_id, radio_sent, signal, value))


def signal(name):
    """Last value received with a signal."""
    return signals.get(name, 0)


async def when_signal(name, stack):
    seen = 0

    async def received():
        nonlocal seen
        while signal_count.get(name, 0) == seen:
            await wait(5)
        seen = signal_count[name]
        return True

    await received()
    while True:
        if not (await multitask(stack(), received(), race=True))[1]:
            await received()


async def sensors_ready():
    await wait(50)
    while None in sensor_values.values():
        await wait(5)


# ---------- Program ----------

score = 0


async def stack_1():
    global score
    while True:
        center_light(0)
        await wait_until(lambda: reflection("A") > 10)
        display_off()
        score = 0
        while not (same(signal("score"), -1)):
            await wait(500)
            # This Code Block transmits a signal to start the dance class.
            send_signal("score", -1)
        await wait_until(lambda: num(signal("score")) > 0)
        center_light(5)
        for _ in range(3):
            await write(score)
            await wait(1)


async def stack_2():
    global score
    # This Code Stack receives the dance move from Charlie and waits until the move is
    # copied.
    send_signal("score", 0)
    display_off()
    if same(signal("dance move"), 1):
        await wait_until(lambda: side_up(Side.TOP))
    if same(signal("dance move"), 2):
        await wait_until(lambda: side_up(Side.LEFT))
    if same(signal("dance move"), 3):
        await wait_until(lambda: side_up(Side.RIGHT))
    if same(signal("dance move"), 4):
        await wait_until(lambda: abs(rate_y()) > 100 or abs(rate_x()) > 100)
    # Each time the dance move is copied, the score is increased.
    score += 1
    send_signal("score", 1)
    await show_for("7707700000990999909900000", 1)


async def stacks():
    await sensors_ready()
    await multitask(
        stack_1(),
        when_signal("dance move", stack_2))


async def main():
    # The program ends when all its stacks end. The other tasks only help.
    await multitask(
        stacks(),
        color_task("A", False, True),
        radio_task(),
        race=True)


run_task(main())
