"""
M.V.P. - MVP Turret

Pybricks version of the LEGO MINDSTORMS Robot Inventor (51515) program.
Translated automatically from the original word blocks. TEST VERSION: checked in a
simulator, not yet on a real robot.

Ports   A: motor,  B: motor,  C: motor,  D: motor,  F: distance sensor

Remote control: Xbox controller (Pybricks supports PlayStation controllers only
on the EV3). It replaces the remote control of the LEGO app.
    Left stick up / down         drive
    Direction pad left / right   steer
    Direction pad up / down      tilt the turret
    A, B buttons                 shoot

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import InventorHub
from pybricks.iodevices import XboxController
from pybricks.parameters import Button, Color, Port, Side, Stop
from pybricks.pupdevices import Motor, UltrasonicSensor
from pybricks.tools import Matrix, StopWatch, multitask, run_task, wait
from umath import floor

hub = InventorHub()
PORTS = {"F": Port.F}

CROSSHAIR = [
    "0090006960990990696000900",
    "0090006960990990696000900",
    "0090006960990990696000900",
    "0090006960990990696000900",
]

# Pybricks cannot play the recorded sounds of the LEGO app, so these short
# melodies replace them: (frequency, milliseconds), 0 = silence.
SOUNDS = {
    "Hydraulics Up": [(200, 80), (240, 80), (280, 80), (330, 80), (390, 80), (460, 150)],
    "Hydraulics Down": [(460, 80), (390, 80), (330, 80), (280, 80), (240, 80), (200, 150)],
    "Shooting": [(1400, 40), (900, 40), (500, 40), (0, 40), (1400, 40), (900, 40), (500, 40),
        (0, 40), (1400, 40), (900, 40), (500, 60)],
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


def round_half_up(value):
    return int(floor(value + 0.5))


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


def motor_power(ports, power):
    for port in ports:
        motors[port].start_power(power)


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


async def motor_run_time(ports, time, direction=1, speed=None):
    await multitask(*[
        motors[p].run_time(time, direction * (motors[p].speed if speed is None else speed))
        for p in ports])


async def motor_go_to_relative(ports, position, speed):
    await multitask(*[
        motors[p].turn(position - motor_position(p), abs(speed)) for p in ports])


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


def distance_lights(port, *lights):
    """Four lights around the eyes, 0 to 100 each."""
    sensor_lights[port] = [round(clamp(num(light), 0, 100)) for light in lights]


timer_clock = StopWatch()


def timer():
    return timer_clock.time() / 1000


def reset_timer():
    timer_clock.reset()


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


def connect_gamepad():
    print("Turn on the Xbox controller and hold its pairing button.")
    hub.light.blink(Color.BLUE, [300, 300])
    pad = XboxController()
    hub.light.off()
    print("Controller connected.")
    return pad


def pad_button(name):
    return name in gamepad.buttons.pressed()


def pad_dpad(direction):
    """Direction pad: up, down, left, right, or no when released."""
    value = gamepad.dpad()
    return value in {"up": (8, 1, 2), "right": (2, 3, 4), "down": (4, 5, 6), "left": (6, 7, 8), "no": (0,)}[direction]


def stick(side, axis):
    x, y = gamepad.joystick_left() if side == "left" else gamepad.joystick_right()
    return x if axis == "x" else y


async def sensors_ready():
    await wait(50)
    while None in sensor_values.values():
        await wait(5)


async def calibrate_mvp():
    """Centers the steering."""
    reset_timer()
    motor_start("A", 1, 80)
    await wait_until(lambda: (motor_actual_speed("A") < 10 and timer() > 0.5) or timer() > 2)
    motor_stop("A")
    await wait(200)
    position = motor_absolute("A")
    motor_set_position("A", position - (15 + round_half_up((position - 90) / 30) * 30))
    await motor_go_to_relative("A", 0, 35)


# ---------- Program ----------

motors = {name: LegoMotor(port) for name, port in (
    ("A", Port.A), ("B", Port.B), ("C", Port.C), ("D", Port.D))}
gamepad = connect_gamepad()


async def stack_1():
    hub.display.orientation(Side.BOTTOM)
    animate(CROSSHAIR, 2, False)
    await calibrate_mvp()
    await motor_run_time("C", 1, 1, 50)
    motor_speed("C", 15)
    while True:
        motor_power("B", stick("left", "y") * -1)
        await wait(1)


async def stack_2():
    motor_power("A", 60)


async def stack_3():
    motor_power("A", -60)


async def stack_4():
    motor_start("C", -1)
    play_sound("Hydraulics Up")
    distance_lights("F", 100, 100, 0, 0)


async def stack_5():
    motor_start("C", 1)
    play_sound("Hydraulics Down")
    distance_lights("F", 0, 0, 100, 100)


async def stack_6():
    broadcast("stop")


async def stack_7():
    motor_stop("AC")
    distance_lights("F", 0, 0, 0, 0)


async def stack_8():
    motor_power("D", 100)
    play_sound("Shooting")
    distance_lights("F", 0, 100, 0, 100)
    reset_timer()


async def stack_9():
    motor_power("D", -100)
    play_sound("Shooting")
    distance_lights("F", 100, 0, 100, 0)
    reset_timer()


async def stack_10():
    # This Code Stack resets the trigger after a shot.
    await motor_go_to_relative("D", 0, 100)
    distance_lights("F", 0, 0, 0, 0)


async def stacks():
    await sensors_ready()
    await multitask(
        stack_1(),
        when(lambda: pad_dpad("left"), stack_2),
        when(lambda: pad_dpad("right"), stack_3),
        when(lambda: pad_dpad("up"), stack_4),
        when(lambda: pad_dpad("down"), stack_5),
        when(lambda: pad_dpad("no"), stack_6, True),
        when_message("stop", stack_7),
        when(lambda: pad_button(Button.A), stack_8),
        when(lambda: pad_button(Button.B), stack_9),
        when(lambda: timer() > 0.25, stack_10))


async def main():
    # The program ends when all its stacks end. The other tasks only help.
    await multitask(
        stacks(),
        distance_task("F"),
        display_task(),
        sound_task(),
        race=True)


run_task(main())
