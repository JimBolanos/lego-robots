"""
Shuttle Simulator I

Pybricks version of the LEGO MINDSTORMS Robot Inventor (51515) program.
Translated automatically from the original word blocks. TEST VERSION: checked in a
simulator, not yet on a real robot.

Ports   A: motor,  B: motor,  C: motor,  D: motor,  E: motor,  F: motor

Uses the radio to talk to other hubs that run a program with the same signals.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import InventorHub
from pybricks.parameters import Port, Stop
from pybricks.pupdevices import Motor
from pybricks.tools import Matrix, StopWatch, multitask, run_task, wait
from umath import radians, sin
from urandom import randint

RADIO_CHANNEL = 51    # must be the same on all the hubs
SIGNALS = ["position", "star"]
try:
    from pybricks.messaging import BLERadio    # Pybricks 4.0 or newer
    hub = InventorHub()
    radio = BLERadio(broadcast_channel=RADIO_CHANNEL, observe_channels=[RADIO_CHANNEL])
except ImportError:
    hub = InventorHub(broadcast_channel=RADIO_CHANNEL, observe_channels=[RADIO_CHANNEL])
    radio = hub.ble

# ---------- Helpers that work like the LEGO blocks ----------

SPEED_100 = 1000      # motor speed in deg/s that equals 100 % in the LEGO app


def clamp(value, low, high):
    return max(low, min(high, value))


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


def letter(index, value):
    value = text(value)
    index = int(index)
    return value[index - 1] if 1 <= index <= len(value) else ""


class LegoMotor:
    """One motor with the settings and stall detection of the LEGO app."""

    def __init__(self, port):
        self.speed = 75
        self.stop_type = Stop.BRAKE
        self.detect_stall = True
        self.zero = 0
        self.job = 0
        self.ok = True
        try:
            self.motor = Motor(port)
        except OSError:
            self.motor = None
            print("No motor on", port)

    def angle(self):
        return self.motor.angle() if self.motor else 0

    def start(self, speed):
        self.job += 1
        if self.motor:
            self.motor.run(round(clamp(speed, -100, 100) * SPEED_100 / 100))

    def start_power(self, power):
        self.job += 1
        if self.motor:
            self.motor.dc(round(clamp(power, -100, 100)))

    def stop(self):
        self.job += 1
        if self.motor:
            if self.stop_type == Stop.COAST:
                self.motor.stop()
            elif self.stop_type == Stop.HOLD:
                self.motor.hold()
            else:
                self.motor.brake()

    async def turn(self, degrees, speed):
        self.job += 1
        job = self.job
        speed = clamp(speed, -100, 100)
        if speed < 0:
            speed, degrees = -speed, -degrees
        if not self.motor or not speed or not round(degrees):
            return
        self.motor.run_angle(max(1, round(speed * SPEED_100 / 100)), round(degrees), self.stop_type, False)
        while self.job == job and not self.motor.done():
            if self.detect_stall and self.motor.stalled():
                self.stop()
            await wait(5)
        self.ok = self.job == job    # False if it stalled or was interrupted

    async def run_time(self, time, speed):
        if time <= 0:
            self.stop()
            return
        self.start(speed)
        job = self.job
        clock = StopWatch()
        while self.job == job and clock.time() < time * 1000:
            if self.detect_stall and self.motor and self.motor.stalled():
                self.stop()
            await wait(5)
        self.ok = self.job == job    # False if it stalled or was interrupted
        if self.ok:
            self.stop()


def motor_speed(ports, speed):
    for port in ports:
        motors[port].speed = clamp(speed, -100, 100)


def motor_stop_type(ports, stop_type):
    for port in ports:
        motors[port].stop_type = stop_type


def motor_acceleration(ports, acceleration):
    for port in ports:
        if motors[port].motor:
            motors[port].motor.stop()
            motors[port].motor.control.limits(acceleration=acceleration)


async def motor_go_to(ports, position, direction="shortest"):
    """Go to an absolute position (0 to 359)."""
    tasks = []
    for port in ports:
        m = motors[port]
        degrees = (round(position) - m.angle()) % 360
        if direction == "shortest":
            if degrees > 180:
                degrees -= 360
        elif degrees < 3 or degrees > 357:
            degrees = 0
        elif direction == "counterclockwise":
            degrees -= 360
        tasks.append(m.turn(degrees, abs(m.speed)))
    await multitask(*tasks)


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


def display_off():
    global animation_job, animation
    animation_job += 1
    animation = None
    hub.display.off()


timer_clock = StopWatch()


def timer():
    return timer_clock.time() / 1000


messages = {}          # message: times sent
finished = {}          # message: last time each receiver finished


def broadcast(message):
    messages[message] = messages.get(message, 0) + 1


async def broadcast_wait(message):
    broadcast(message)
    count = messages[message]
    while messages[message] == count and any([n < count for n in finished.get(message, {}).values()]):
        await wait(5)


async def when_message(message, stack):
    done = finished.setdefault(message, {})
    done[stack] = 0
    seen = 0

    async def received():
        nonlocal seen
        while messages.get(message, 0) == seen:
            await wait(5)
        seen = messages[message]
        return True

    await received()
    while True:
        if not (await multitask(stack(), received(), race=True))[1]:
            done[stack] = seen
            await received()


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


# ---------- Program ----------

motors = {name: LegoMotor(port) for name, port in (
    ("A", Port.A), ("B", Port.B), ("C", Port.C), ("D", Port.D), ("E", Port.E), ("F", Port.F))}

x = 0
y = 0
z = 0


async def stack_1():
    global x, y, z
    # This Code gets the Shuttle Simulator ready to play.
    motor_speed("ABCDEF", 50)
    motor_stop_type("ABCDEF", Stop.HOLD)
    motor_acceleration("ABCDEF", 800)
    await motor_go_to("ABCDEF", 0)
    x = 0
    y = 0
    z = 0
    await broadcast_wait("update")
    while not (num(signal("position")) > 0):
        z = 30 * sin(radians(60 * timer()))
        await broadcast_wait("update")
        await wait(1)


async def stack_2():

    async def side_1a():
        await motor_go_to("B", y * -4 - x - z - 45)

    async def side_1b():
        await motor_go_to("A", y * -10 - x + z + 45)

    await multitask(side_1a(), side_1b())


async def stack_3():

    async def side_2a():
        await motor_go_to("C", y * 7 - z - 45)

    async def side_2b():
        await motor_go_to("E", y * 7 + z + 45)

    await multitask(side_2a(), side_2b())


async def stack_4():

    async def side_3a():
        await motor_go_to("F", x - (y * 10) - z - 45)

    async def side_3b():
        await motor_go_to("D", x - (y * 4) + z + 45)

    await multitask(side_3a(), side_3b())


async def stack_5():
    global x, y, z
    x = (num(letter(1, signal("position"))) - 8) * 5
    y = num(letter(2, signal("position"))) - 5
    z = (num(letter(3, signal("position"))) - 5) * 10
    await broadcast_wait("update")


async def stack_6():
    display_off()
    await wait(1000)
    if same(signal("star"), 1):
        show("9500050000000000000000000")
    if same(signal("star"), 2):
        show("0005900005000000000000000")
    if same(signal("star"), 3):
        show("0000000000000000000500059")
    if same(signal("star"), 4):
        show("0000000000000005000095000")


async def stacks():
    await multitask(
        stack_1(),
        when_message("update", stack_2),
        when_message("update", stack_3),
        when_message("update", stack_4),
        when_signal("position", stack_5),
        when_signal("star", stack_6))


async def main():
    # The program ends when all its stacks end. The other tasks only help.
    await multitask(
        stacks(),
        radio_task(),
        race=True)


run_task(main())
