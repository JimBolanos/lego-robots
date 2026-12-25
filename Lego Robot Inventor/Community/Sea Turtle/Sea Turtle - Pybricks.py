"""
Sea Turtle

Pybricks version of the LEGO MINDSTORMS Robot Inventor (51515) program.
Translated automatically from the original word blocks. TEST VERSION: checked in a
simulator, not yet on a real robot.

Ports   A: distance sensor,  B: color sensor,  C: motor,  D: motor,  E: motor,  F: motor

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import InventorHub
from pybricks.parameters import Axis, Button, Color, Port, Stop
from pybricks.pupdevices import ColorSensor, Motor, UltrasonicSensor
from pybricks.tools import Matrix, StopWatch, multitask, run_task, wait

hub = InventorHub()
PORTS = {"A": Port.A, "B": Port.B}

CHOOSE = [
    "9000000000000000000000000",
    "9900099000000000000000000",
    "9090009900999000000000000",
    "9000009090009900999000000",
    "9000009000009090009900999",
    "0000900000000000000000000",
    "0009900099000000000000000",
    "0090900990009990000000000",
    "0000909090099000999000000",
    "0000900090909009900099900",
]

LEFT = [
    "1098709876987650987610987",
    "6543254321432105432165432",
]

FORWARD = [
    "1090109890987898767876567",
    "0989098789876787656765456",
    "9878987678765676545654345",
    "8767876567654565434543234",
    "7656765456543454323432123",
    "6545654345432343212321012",
    "5434543234321232101210901",
    "4323432123210121090109890",
    "3212321012109010989098789",
    "2101210901098909878987678",
]

RIGHT = [
    "7890167890567896789078901",
    "2345612345012341234523456",
]

BACKWARD = [
    "7656787678987890989020902",
    "6545676567876789878909890",
    "5434565456765678767898789",
    "4323454345654567656787678",
    "3212343234543456545676567",
    "2101232123432345434565456",
    "1090121012321234323454345",
    "0989010901210123212343234",
    "9878909890109012101232123",
    "8767898789098901090121012",
]

SPINNING = [
    "0000001789000009871000000",
    "0000000178900098710000000",
    "0000090117800087110900000",
    "0000089111700071119800000",
    "0000078911100011198700000",
    "0000017891100011987100000",
    "0000011789100019871100000",
    "0000011178900098711100000",
    "0000091117800087111900000",
    "0000089111700071119800000",
    "0000078911100011198700000",
    "0000017891100011987100000",
]

# Pybricks cannot play the recorded sounds of the LEGO app, so these short
# melodies replace them: (frequency, milliseconds), 0 = silence.
SOUNDS = {
    "Yipee": [(660, 90), (880, 90), (1100, 90), (1320, 220)],
    "Hit": [(300, 50), (180, 120)],
    "Celebrate": [(523, 120), (659, 120), (784, 120), (1047, 200), (784, 100), (1047, 350)],
}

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


def item(index, items):
    index = int(index)
    return items[index - 1] if 1 <= index <= len(items) else ""


def delete_item(index, items):
    if 1 <= index <= len(items):
        items.pop(int(index) - 1)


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


async def motor_turn(ports, degrees, speed=None):
    await multitask(*[
        motors[p].turn(degrees, motors[p].speed if speed is None else speed)
        for p in ports])


async def motor_run_time(ports, time, direction=1, speed=None):
    await multitask(*[
        motors[p].run_time(time, direction * (motors[p].speed if speed is None else speed))
        for p in ports])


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


sensor_lights = {}


async def distance_task(port_name):
    key = "distance " + port_name
    sensor_values[key] = None
    try:
        sensor = UltrasonicSensor(PORTS[port_name])
    except OSError:
        print("No distance sensor on port", port_name)
        sensor_values[key] = 200
        return
    lights = None
    while True:
        wanted = sensor_lights.get(port_name)
        if wanted != lights:
            lights = wanted
            await sensor.lights.on(lights)
        sensor_values[key] = await sensor.distance() / 10
        await wait(5)


def distance(port):
    """Distance in cm, 200 if nothing is detected."""
    return sensor_values["distance " + port]


def distance_lights(port, *lights):
    """Four lights around the eyes, 0 to 100 each."""
    sensor_lights[port] = [round(clamp(num(light), 0, 100)) for light in lights]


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


stop_count = 0
stop_author = None


async def stop_other_stacks(author):
    global stop_count, stop_author
    stop_count += 1
    stop_author = author
    await wait(20)


async def stoppable(stack):
    """Runs a stack until it ends or another stack stops it."""
    async def stopped():
        count = stop_count
        while True:
            if stop_count != count:
                if stop_author != stack:
                    return
                count = stop_count
            await wait(5)
    await multitask(stack(), stopped(), race=True)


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
        if not (await multitask(stoppable(stack), received(), race=True))[1]:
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
        if not (await multitask(stoppable(stack), happened(), race=True))[1]:
            await happened()


async def sensors_ready():
    await wait(50)
    while None in sensor_values.values():
        await wait(5)


# ---------- Program ----------

motors = {name: LegoMotor(port) for name, port in (
    ("C", Port.C), ("D", Port.D), ("E", Port.E), ("F", Port.F))}

color_ = 0
colors = []


async def stack_1():
    colors.clear()
    motor_speed("CDEF", 40)
    animate(CHOOSE, 4, True)


async def stack_2():
    await stop_other_stacks(stack_2)
    distance_lights("A", 100, 100, 100, 100)
    while True:
        center_light(4)
        show("0696069696696966969606960")
        play_sound("Yipee")
        await motor_go_to("CDEF", 0)
        motor_start("CE", -1)
        motor_start("DF", 1)
        await wait_until(lambda: distance("A") < 20)
        center_light(9)
        show("9000909090009000909090009")
        motor_start("CDEF", 1)
        await wait(5000)
        await wait_until(lambda: distance("A") > 30)


async def stack_3():
    global color_
    await stop_other_stacks(stack_3)
    distance_lights("A", 0, 0, 0, 0)
    motor_stop("CDEF")
    while True:
        show("0696069696696966969606960")
        # Program a sequence of five commands. Show a color and tap the Hub to store each
        # command.
        for _ in range(5):
            while not (tapped() and 3 <= color_ <= 10):
                color_ = color("B")
                center_light(color_)
                await wait(1)
            colors.append(color_)
            await play_sound_wait("Hit")
        await play_sound_wait("Celebrate")
        # Execute each command in sequence. Each color corresponds to a command. Blue (3) =
        # Turn left, Green (5) = Move forward, Yellow (7) = Turn right, Red (9) = Move
        # backward, White (10) = Spin around.
        for _ in range(round(len(colors))):
            await motor_go_to("CDEF", 0)
            center_light(num(item(1, colors)))
            await broadcast_wait(text(item(1, colors)))
            delete_item(1, colors)
            await wait(1)


async def stack_4():
    animate(LEFT, 2, True)
    await motor_turn("CDEF", 2160)


async def stack_5():
    animate(FORWARD, 10, True)
    motor_start("CE", -1)
    motor_start("DF", 1)
    await wait(5000)
    motor_stop("CDEF")


async def stack_6():
    animate(RIGHT, 2, True)
    await motor_turn("CDEF", -2160)


async def stack_7():
    animate(BACKWARD, 10, True)
    motor_start("CE", 1)
    motor_start("DF", -1)
    await wait(5000)
    motor_stop("CDEF")


async def stack_8():
    animate(SPINNING, 8, True)
    for _ in range(5):
        await motor_run_time("CDEF", 1)
        await motor_run_time("CDEF", 1, -1)
        await wait(1)


async def stacks():
    await sensors_ready()
    await multitask(
        stoppable(stack_1),
        when(lambda: button(Button.LEFT), stack_2),
        when(lambda: button(Button.RIGHT), stack_3),
        when_message("3", stack_4),
        when_message("5", stack_5),
        when_message("7", stack_6),
        when_message("9", stack_7),
        when_message("10", stack_8))


async def main():
    # The program ends when all its stacks end. The other tasks only help.
    await multitask(
        stacks(),
        color_task("B", True, False),
        distance_task("A"),
        display_task(),
        sound_task(),
        tap_task(),
        race=True)


run_task(main())
