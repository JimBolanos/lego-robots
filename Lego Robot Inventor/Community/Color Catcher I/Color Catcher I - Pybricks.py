"""
Color Catcher I

Pybricks version of the LEGO MINDSTORMS Robot Inventor (51515) program.
Translated automatically from the original word blocks. TEST VERSION: checked in a
simulator, not yet on a real robot.

Ports   A: motor,  B: color sensor,  C: motor,  D: motor

Uses the radio to talk to other hubs that run a program with the same signals.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import InventorHub
from pybricks.parameters import Axis, Button, Color, Port, Stop
from pybricks.pupdevices import ColorSensor, Motor
from pybricks.tools import Matrix, StopWatch, multitask, run_task, wait
from urandom import randint

RADIO_CHANNEL = 51    # must be the same on all the hubs
SIGNALS = ["catcher", "color", "connect", "score", "winner"]
try:
    from pybricks.messaging import BLERadio    # Pybricks 4.0 or newer
    hub = InventorHub()
    radio = BLERadio(broadcast_channel=RADIO_CHANNEL, observe_channels=[RADIO_CHANNEL])
except ImportError:
    hub = InventorHub(broadcast_channel=RADIO_CHANNEL, observe_channels=[RADIO_CHANNEL])
    radio = hub.ble
PORTS = {"B": Port.B}

# Pybricks cannot play the recorded sounds of the LEGO app, so these short
# melodies replace them: (frequency, milliseconds), 0 = silence.
SOUNDS = {
    "Wow": [(400, 100), (600, 100), (900, 200), (600, 200)],
    "Mission Accomplished": [(523, 150), (523, 80), (659, 150), (784, 150), (1047, 400)],
}

# ---------- Helpers that work like the LEGO blocks ----------

SPEED_100 = 1000      # motor speed in deg/s that equals 100 % in the LEGO app
CM_PER_TURN = 17.5    # distance of one wheel rotation, same as the LEGO app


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


async def seconds(time):
    await wait(max(1, round(time * 1000)))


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


move_ports = "AB"
move_default_speed = 50


def move_motors(ports):
    """Choose the left and right motor."""
    global move_ports
    move_ports = ports


def move_speed(speed):
    global move_default_speed
    move_default_speed = clamp(speed, -100, 100)


def steer(steering, speed):
    """Speed of the left and right wheel."""
    steering = clamp(steering, -100, 100)
    if abs(steering) == 100:
        left, right = steering, -steering
    else:
        left, right = min(100, 100 + steering), min(100, 100 - steering)
    speed = clamp(speed, -100, 100) / 100
    return left * speed, right * speed


async def move(amount, unit="cm", steering=0, speed=None):
    left, right = steer(steering, move_default_speed if speed is None else speed)
    a, b = motors[move_ports[0]], motors[move_ports[1]]
    if unit == "seconds":
        await multitask(a.run_time(amount, -left), b.run_time(amount, right))
        return
    top = max(abs(left), abs(right))
    if not top:
        return
    if unit == "cm":
        amount = amount * 360 / CM_PER_TURN
    elif unit == "rotations":
        amount = amount * 360
    await multitask(a.turn(-amount * abs(left) / top, left), b.turn(amount * abs(right) / top, right))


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


async def sound_done():
    job = sound_job
    while sound_busy and job == sound_job:
        await wait(5)


def play_sound(name):
    play_notes(SOUNDS[name])


async def play_sound_wait(name):
    play_sound(name)
    await sound_done()


def note(key):
    """Frequency of a piano key (60 = middle C)."""
    return round(440 * 2 ** ((num(key) - 69) / 12))


async def beep_for(key, time):
    play_notes([(note(key), max(10, int(time * 1000)))])
    await sound_done()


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


def button(name):
    return name in hub.buttons.pressed()


TAP_FORCE = 5000       # raise it if the robot detects taps by itself
tap_clock = StopWatch()
tap_seen = False


async def tap_task():
    """Detects taps as sudden changes of acceleration."""
    global tap_seen
    axes = (Axis.X, Axis.Y, Axis.Z)
    old = [hub.imu.acceleration(axis) for axis in axes]
    while True:
        await wait(5)
        new = [hub.imu.acceleration(axis) for axis in axes]
        if max([abs(a - b) for a, b in zip(old, new)]) > TAP_FORCE:
            tap_seen = True
            tap_clock.reset()
        old = new


def tapped():
    return tap_seen and tap_clock.time() < 100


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

motors = {name: LegoMotor(port) for name, port in (
    ("A", Port.A), ("C", Port.C), ("D", Port.D))}

color_ = 0
player_1 = 0
player_2 = 0
catcher = 0
last_color = 0


async def new_color():
    global catcher, color_, last_color
    last_color = color_
    while not (not same(color_, last_color)):
        color_ = letter(randint(1, 4), 3579)
        await wait(1)
    catcher = 0
    send_signal("color", color_)
    center_light(num(color_))


async def score(catcher_):
    global player_1, player_2
    if same(catcher_, 1):
        player_1 += 1
        await write(player_1)
        await play_sound_wait("Wow")
        if player_1 == 5:
            send_signal("winner", 1)
            await show_for("9909999099000009000909990", 2)
            await play_sound_wait("Mission Accomplished")
            raise SystemExit
    if same(catcher_, 2):
        player_2 += 1
        send_signal("score", player_2)
        await wait(1000)
        if player_2 == 5:
            send_signal("winner", 2)
            await show_for("9909999099000000999090009", 4)
            raise SystemExit


async def stack_1():
    move_motors("DC")
    move_speed(25)
    motor_speed("A", 100)
    broadcast("start")
    while True:
        await motor_go_to("A", 45)
        await motor_go_to("A", 315)
        await wait(1)


async def stack_2():
    await move(10, "cm")


async def stack_3():
    await move(70, "degrees", 100)


async def stack_4():
    await move(70, "degrees", -100)


async def stack_5():
    # This gets the first Color Catcher ready to play a game of color catching.
    while not (same(signal("connect"), 2)):
        send_signal("connect", 0)
        await wait(1)
    send_signal("connect", 1)
    await beep_for(72, 0.2)
    send_signal("score", player_2)
    send_signal("color", color_)


async def stack_6():
    global catcher, player_1, player_2
    player_1 = 0
    player_2 = 0
    await write(player_1)
    send_signal("score", player_2)
    await new_color()
    while True:
        if same(catcher, 0):
            if color("B") == num(color_):
                catcher = 1
        else:
            await score(catcher)
            await new_color()
        await wait(1)


async def stack_7():
    global catcher
    catcher = signal("catcher")


async def stacks():
    await sensors_ready()
    await multitask(
        stack_1(),
        when(lambda: tapped(), stack_2),
        when(lambda: button(Button.LEFT), stack_3),
        when(lambda: button(Button.RIGHT), stack_4),
        when_message("start", stack_5),
        when_message("start", stack_6),
        when_signal("catcher", stack_7))


async def main():
    # The program ends when all its stacks end. The other tasks only help.
    await multitask(
        stacks(),
        color_task("B", True, False),
        sound_task(),
        tap_task(),
        radio_task(),
        race=True)


run_task(main())
