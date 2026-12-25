"""
Shuttle Simulator II

Pybricks version of the LEGO MINDSTORMS Robot Inventor (51515) program.
Translated automatically from the original word blocks. TEST VERSION: checked in a
simulator, not yet on a real robot.

Ports   A: color sensor,  D: motor,  E: color sensor

Uses the radio to talk to other hubs that run a program with the same signals.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import InventorHub
from pybricks.parameters import Color, Port, Stop
from pybricks.pupdevices import ColorSensor, Motor
from pybricks.tools import StopWatch, multitask, run_task, wait
from umath import atan2, degrees, floor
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
PORTS = {"A": Port.A, "E": Port.E}

# Pybricks cannot play the recorded sounds of the LEGO app, so these short
# melodies replace them: (frequency, milliseconds), 0 = silence.
SOUNDS = {
    "Deactivate": [(880, 100), (660, 100), (440, 200)],
}

# ---------- Helpers that work like the LEGO blocks ----------

SPEED_100 = 1000      # motor speed in deg/s that equals 100 % in the LEGO app


def clamp(value, low, high):
    return max(low, min(high, value))


def text(value):
    """Convert a value to text the way word blocks do."""
    if isinstance(value, float) and value == int(value):
        value = int(value)
    return str(value)


def round_half_up(value):
    return int(floor(value + 0.5))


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


sound_notes = None
sound_job = 0
sound_busy = False


async def sound_task():
    """Plays the sounds in the background."""
    global sound_notes, sound_busy
    while True:
        if sound_notes is None:
            await wait(5)
            continue
        notes = sound_notes
        job = sound_job
        sound_notes = None
        for frequency, time in notes:
            if frequency:
                while True:
                    await hub.speaker.beep(frequency, time or 100)
                    if time or job != sound_job:
                        break
            else:
                await wait(time)
            if job != sound_job:
                break
        if job == sound_job:
            sound_busy = False


def play_notes(notes):
    global sound_notes, sound_job, sound_busy
    sound_job += 1
    sound_notes = notes
    sound_busy = True


def play_sound(name):
    play_notes(SOUNDS[name])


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


def pitch():
    return -hub.imu.tilt()[0]


def roll():
    return hub.imu.tilt()[1]


messages = {}          # message: times sent
finished = {}          # message: last time each receiver finished


def broadcast(message):
    messages[message] = messages.get(message, 0) + 1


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


async def when(condition, stack, before=False):
    """Runs a stack every time the condition becomes true."""
    async def happened():
        nonlocal before
        while True:
            now = condition()
            if now and not before:
                before = True
                return True
            before = now
            await wait(10)

    await happened()
    while True:
        if not (await multitask(stack(), happened(), race=True))[1]:
            await happened()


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


async def sensors_ready():
    await wait(50)
    while None in sensor_values.values():
        await wait(5)


# ---------- Program ----------

motors = {name: LegoMotor(port) for name, port in (
    ("D", Port.D),)}

x = 0
y = 0
z = 0
star = 0


async def stack_1():
    global star, x, y, z
    motor_speed("D", 40)
    await motor_go_to("D", 330)
    star = 0
    x = 0
    y = 0
    z = 0
    while True:
        x = round_half_up(roll() / -8)
        y = round_half_up(pitch() / -5)
        if color("A") == 3:
            z = 0
        else:
            z = -3
        # This transmits the desired shuttle position on the three axes as a single message.
        send_signal("position", text(x + 5) + text(y + 5) + text(z + 5))
        await wait(200)


async def stack_2():
    # When you cover the Color Sensor, the probe tries to capture a star dust sample.
    if star == 0:
        broadcast("new star")
    else:
        await motor_go_to("D", 50)
        if z == -3 and min(abs(x), abs(y)) > 1:
            if star - 1 == round_half_up((degrees(atan2(y, x)) - 45) / 90) % 4:
                broadcast("new star")
                await wait(500)
                play_sound("Deactivate")
        await wait(500)
        await motor_go_to("D", 330)


async def stack_3():
    global star
    star = randint(1, 4)
    send_signal("star", star)


async def stacks():
    await sensors_ready()
    await multitask(
        stack_1(),
        when(lambda: reflection("E") > 30, stack_2),
        when_message("new star", stack_3))


async def main():
    # The program ends when all its stacks end. The other tasks only help.
    await multitask(
        stacks(),
        color_task("A", True, False),
        color_task("E", False, True),
        sound_task(),
        radio_task(),
        race=True)


run_task(main())
