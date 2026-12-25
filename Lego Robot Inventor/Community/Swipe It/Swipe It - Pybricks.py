"""
Swipe It

Pybricks version of the LEGO MINDSTORMS Robot Inventor (51515) program.
Translated automatically from the original word blocks. TEST VERSION: checked in a
simulator, not yet on a real robot.

Ports   A: motor,  B: motor,  C: motor,  E: color sensor

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import InventorHub
from pybricks.parameters import Button, Color, Port, Side, Stop
from pybricks.pupdevices import ColorSensor, Motor
from pybricks.tools import Matrix, StopWatch, multitask, run_task, wait

hub = InventorHub()
PORTS = {"E": Port.E}

COUNTDOWN = [
    "0999009000099900009009990",
    "0909009090099900009000090",
    "0999000090099900009009990",
    "0999000090099900900009990",
    "0090009900009000090009990",
    "9999999999999999999999999",
]

# Pybricks cannot play the recorded sounds of the LEGO app, so these short
# melodies replace them: (frequency, milliseconds), 0 = silence.
SOUNDS = {
    "Reverse": [(1000, 300), (0, 200), (1000, 300), (0, 200), (1000, 300)],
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


move_ports = "AB"
move_default_speed = 50


def move_motors(ports):
    """Choose the left and right motor."""
    global move_ports
    move_ports = ports


def move_start_tank(left, right):
    motors[move_ports[0]].start(-left)
    motors[move_ports[1]].start(right)


def move_stop():
    for port in move_ports:
        motors[port].stop()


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


def display_off():
    global animation_job, animation
    animation_job += 1
    animation = None
    hub.display.off()


def set_pixel(x, y, value):
    x, y = round(x), round(y)
    if 1 <= x <= 5 and 1 <= y <= 5:
        hub.display.pixel(y - 1, x - 1, round(clamp(value, 0, 100)))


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


def note(key):
    """Frequency of a piano key (60 = middle C)."""
    return round(440 * 2 ** ((num(key) - 69) / 12))


async def beep_for(key, time):
    play_notes([(note(key), max(10, int(time * 1000)))])
    await sound_done()


def stop_sound():
    global sound_job, sound_notes, sound_busy
    sound_job += 1
    sound_notes = None
    sound_busy = False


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


def reflection(port):
    return sensor_values["reflection " + port]


def button(name):
    return name in hub.buttons.pressed()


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


async def sensors_ready():
    await wait(50)
    while None in sensor_values.values():
        await wait(5)


# ---------- Program ----------

motors = {name: LegoMotor(port) for name, port in (
    ("A", Port.A), ("B", Port.B), ("C", Port.C))}

right = 0
left = 0


async def stack_1():
    global left, right
    hub.display.orientation(Side.BOTTOM)
    move_motors("BA")
    motor_speed("C", 75)
    await wait_until(lambda: button(Button.LEFT))
    left = 40
    await wait_until(lambda: button(Button.RIGHT))
    right = 40
    await wait_until(lambda: reflection("E") > 5)
    animate(COUNTDOWN, 1, False)
    for _ in range(5):
        await beep_for(60, 0.2)
        await wait(800)
    motor_start("C", 1)
    display_off()
    while True:
        # Swipe It keeps swiping while the Color Sensor detects a surface, otherwise it stops
        # moving.
        if reflection("E") < 1:
            move_stop()
            motor_stop("C")
            stop_sound()
            show("9000900000000000000000000")
            await wait_until(lambda: reflection("E") > 5)
            await wait(1000)
        else:
            set_pixel(1, 1, 50 - left)
            set_pixel(5, 1, 50 - right)
            move_start_tank(left, right)
            motor_start("C", 1)
        await wait(1)


async def stack_2():
    global left
    await wait(400)
    left = 40
    stop_sound()


async def stack_3():
    global left
    left = -40
    play_sound("Reverse")


async def stack_4():
    global right
    await wait(400)
    right = 40
    stop_sound()


async def stack_5():
    global right
    right = -40
    play_sound("Reverse")


async def stacks():
    await sensors_ready()
    await multitask(
        stack_1(),
        when(lambda: button(Button.LEFT), stack_2),
        when(lambda: not button(Button.LEFT), stack_3, True),
        when(lambda: button(Button.RIGHT), stack_4),
        when(lambda: not button(Button.RIGHT), stack_5, True))


async def main():
    # The program ends when all its stacks end. The other tasks only help.
    await multitask(
        stacks(),
        color_task("E", False, True),
        display_task(),
        sound_task(),
        race=True)


run_task(main())
