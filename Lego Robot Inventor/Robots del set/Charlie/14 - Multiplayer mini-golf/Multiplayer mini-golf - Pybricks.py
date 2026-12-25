"""
Charlie - Multiplayer mini-golf

Pybricks version of the LEGO MINDSTORMS Robot Inventor (51515) program.
Translated automatically from the original word blocks. TEST VERSION: checked in a
simulator, not yet on a real robot.

Ports   B: motor,  C: color sensor,  E: motor

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import InventorHub
from pybricks.parameters import Color, Port, Side, Stop
from pybricks.pupdevices import ColorSensor, Motor
from pybricks.tools import Matrix, StopWatch, multitask, run_task, wait

hub = InventorHub()
PORTS = {"C": Port.C}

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

HAPPY = [
    "7707700000980988908900000",
    "7707700000890899809800000",
]

# Pybricks cannot play the recorded sounds of the LEGO app, so these short
# melodies replace them: (frequency, milliseconds), 0 = silence.
SOUNDS = {
    "1234": [(880, 120), (0, 380), (880, 120), (0, 380), (880, 120), (0, 380), (880, 120), (0,
        380)],
    "Yes": [(660, 100), (990, 200)],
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


async def motor_turn(ports, degrees, speed=None):
    await multitask(*[
        motors[p].turn(degrees, motors[p].speed if speed is None else speed)
        for p in ports])


async def motor_run_time(ports, time, direction=1, speed=None):
    await multitask(*[
        motors[p].run_time(time, direction * (motors[p].speed if speed is None else speed))
        for p in ports])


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


async def sensors_ready():
    await wait(50)
    while None in sensor_values.values():
        await wait(5)


# ---------- Program ----------

motors = {name: LegoMotor(port) for name, port in (
    ("B", Port.B), ("E", Port.E))}


async def stack_1():
    center_light(0)
    hub.display.orientation(Side.LEFT)
    animate(BLINKING, 8, True)
    motor_speed("B", 80)
    await motor_run_time("B", 1, -1)
    while True:
        await wait_until(lambda: color("C") == 9)
        await play_sound_wait("1234")
        # This Code Block determines how far Charlie's arm will swing to hit the ball.
        await motor_turn("B", 235)
        await motor_run_time("B", 1, -1)
        animate(HAPPY, 8, True)
        await play_sound_wait("Yes")
        # Change this value to make Charlie turn more or less between shots.
        await motor_turn("E", 880)
        animate(BLINKING, 8, True)


async def stacks():
    await sensors_ready()
    await stack_1()


async def main():
    # The program ends when all its stacks end. The other tasks only help.
    await multitask(
        stacks(),
        color_task("C", True, False),
        display_task(),
        sound_task(),
        race=True)


run_task(main())
