"""
Dance Class I

Pybricks version of the LEGO MINDSTORMS Robot Inventor (51515) program.
Translated automatically from the original word blocks. TEST VERSION: checked in a
simulator, not yet on a real robot.

Ports   A: motor,  B: motor,  E: motor,  F: motor

Uses the radio to talk to other hubs that run a program with the same signals.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import InventorHub
from pybricks.parameters import Color, Port, Side, Stop
from pybricks.pupdevices import Motor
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

BLINKING = [
    "7707700000990999909900000",
    "7707700000990999909900000",
    "7707700000990999909900000",
    "7707700000990999909900000",
    "7707700000990999909900000",
    "7707700000000007707700000",
    "7707700000000000000000000",
    "7707700000000008808800000",
    "7707700000990999909900000",
    "7707700000990999909900000",
    "7707700000990999909900000",
    "7707700000990999909900000",
    "7707700000990999909900000",
    "7707700000990999909900000",
    "7707700000990999909900000",
    "7707700000990999909900000",
]

LOOKING_UP = [
    "7707700000990998808800000",
    "7707700000880887707700000",
    "7707700000770776606600000",
    "7707700000660669909900000",
]

LOOKING_DOWN = [
    "7707700000990996606600000",
    "7707700000880889909900000",
    "7707700000770778808800000",
    "7707700000660667707700000",
]

DIZZY = [
    "7707700000880888909800000",
    "7707700000880889808900000",
    "7707700000980898808800000",
    "7707700000890988808800000",
    "7707700000880888909800000",
    "7707700000880889808900000",
    "7707700000980898808800000",
    "7707700000890988808800000",
    "7707700000880888909800000",
    "7707700000990999909900000",
]

# Pybricks cannot play the recorded sounds of the LEGO app, so these short
# melodies replace them: (frequency, milliseconds), 0 = silence.
SOUNDS = {
    "1234": [(880, 120), (0, 380), (880, 120), (0, 380), (880, 120), (0, 380), (880, 120), (0,
        380)],
    "Yipee": [(660, 90), (880, 90), (1100, 90), (1320, 220)],
    "Wow": [(400, 100), (600, 100), (900, 200), (600, 200)],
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


async def wait_until(condition):
    await wait(10)
    while not condition():
        await wait(5)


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


def motor_start(ports, direction=1, speed=None):
    for port in ports:
        m = motors[port]
        m.start(direction * (m.speed if speed is None else speed))


def motor_stop(ports):
    for port in ports:
        motors[port].stop()


def motor_set_position(ports, position=0):
    for port in ports:
        motors[port].zero = motors[port].angle() - position


def motor_position(port):
    """Relative position in degrees."""
    return motors[port].angle() - motors[port].zero


def motor_absolute(port):
    """Absolute position, 0 to 359 degrees."""
    return motors[port].angle() % 360


def motor_actual_speed(port):
    """Measured speed in %."""
    m = motors[port].motor
    return round(m.speed() * 100 / SPEED_100) if m else 0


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


async def motor_go_to_relative(ports, position, speed):
    await multitask(*[
        motors[p].turn(position - motor_position(p), abs(speed)) for p in ports])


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


async def display_task():
    """Plays the animations in the background."""
    global animation, animation_busy
    while True:
        if animation is None:
            await wait(5)
            continue
        frames, time, loop = animation
        job = animation_job
        animation = None
        animation_busy = True
        frames = [picture(frame) for frame in frames]
        while job == animation_job:
            for frame in frames:
                hub.display.icon(frame)
                clock = StopWatch()
                while clock.time() < time and job == animation_job:
                    await wait(5)
                if job != animation_job:
                    break
            if not loop:
                break
        if job == animation_job:
            animation_busy = False


def animate(frames, fps, loop):
    global animation, animation_job, animation_busy
    animation_job += 1
    animation_busy = True
    animation = (frames, 1000 // fps, loop)


def show(digits):
    """Show a picture: 25 digits, 0 = off and 9 = brightest."""
    global animation_job, animation
    animation_job += 1
    animation = None
    hub.display.icon(picture(digits))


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


sensor_values = {}      # last value of each sensor, updated in the background


def color(port):
    """Number of the color seen by the sensor, -1 if none."""
    return sensor_values["color " + port]


timer_clock = StopWatch()


def timer():
    return timer_clock.time() / 1000


def reset_timer():
    timer_clock.reset()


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


async def calibrate_charlie():
    """Moves both arms to their home position."""
    reset_timer()
    motor_start("B", 1, 70)
    motor_start("F", 1, -70)
    await wait_until(lambda: (motor_actual_speed("B") < 15 and timer() > 0.25) or timer() > 1)
    motor_stop("B")
    await wait_until(lambda: (motor_actual_speed("F") > -15 and timer() > 0.25) or timer() > 1)
    motor_stop("F")
    await wait(200)
    motor_set_position("B", motor_absolute("B"))
    motor_set_position("F", motor_absolute("F") - 360)
    await motor_go_to_relative("BF", 0, 30)


# ---------- Program ----------

motors = {name: LegoMotor(port) for name, port in (
    ("A", Port.A), ("B", Port.B), ("E", Port.E), ("F", Port.F))}

last_dance_move = 0
dance_move = 0


async def new_dance_move():
    global dance_move, last_dance_move
    last_dance_move = dance_move
    while not (not dance_move == last_dance_move):
        dance_move = randint(1, 4)
        await wait(1)
    await broadcast_wait(text(dance_move))


async def stack_1():
    center_light(0)
    hub.display.orientation(Side.LEFT)
    animate(BLINKING, 8, True)
    await calibrate_charlie()
    move_motors("AE")
    move_speed(50)
    motor_speed("BF", 50)
    while not (same(signal("score"), -1)):
        await new_dance_move()
        await wait(2000)
    broadcast("start")


async def stack_2():
    # This Code Stack starts the dance class when the Controller is detected.
    while True:
        send_signal("score", -1)
        animate(BLINKING, 8, True)
        await motor_go_to("BF", 0)
        await play_sound_wait("1234")
        reset_timer()
        while not (timer() > 30):
            await new_dance_move()
            send_signal("dance move", dance_move)
            await wait(200)
            # This Code makes Charlie wait for you to copy its move.
            await wait_until(lambda: num(signal("score")) > 0)
            play_sound("Yipee")
        send_signal("score", 1)
        animate(BLINKING, 8, True)
        await motor_go_to("BF", 0)
        await play_sound_wait("Wow")
        await wait(3000)
        await wait_until(lambda: same(signal("score"), -1))


async def stack_3():
    animate(BLINKING, 8, True)

    async def side_1a():
        await motor_go_to("B", 10)

    async def side_1b():
        await motor_go_to("F", 350)

    await multitask(side_1a(), side_1b())


async def stack_4():
    animate(LOOKING_UP, 4, True)

    async def side_2a():
        await motor_go_to("B", 100)

    async def side_2b():
        await motor_go_to("F", 260)

    await multitask(side_2a(), side_2b())


async def stack_5():
    animate(LOOKING_DOWN, 5, True)

    async def side_3a():
        await motor_go_to("B", 300)

    async def side_3b():
        await motor_go_to("F", 60)

    await multitask(side_3a(), side_3b())


async def stack_6():
    show("7707700000880888909800000")
    await move(40, "cm", 100)
    animate(DIZZY, 8, False)


async def stacks():
    await multitask(
        stack_1(),
        when_message("start", stack_2),
        when_message("1", stack_3),
        when_message("2", stack_4),
        when_message("3", stack_5),
        when_message("4", stack_6))


async def main():
    # The program ends when all its stacks end. The other tasks only help.
    await multitask(
        stacks(),
        display_task(),
        sound_task(),
        radio_task(),
        race=True)


run_task(main())
