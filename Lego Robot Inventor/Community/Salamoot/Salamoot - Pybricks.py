"""
Salamoot

Pybricks version of the LEGO MINDSTORMS Robot Inventor (51515) program.
Translated automatically from the original word blocks. TEST VERSION: checked in a
simulator, not yet on a real robot.

Ports   A: distance sensor,  B: color sensor,  C: motor,  D: motor,  E: motor

Remote control: Xbox controller (Pybricks supports PlayStation controllers only
on the EV3). It replaces the remote control of the LEGO app.
    Left stick up / down      walk forward / backward
    Left stick left / right   turn
    A, B, X buttons           sounds
    MENU button               turbo mode on / off

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import InventorHub
from pybricks.iodevices import XboxController
from pybricks.parameters import Button, Color, Port, Stop
from pybricks.pupdevices import ColorSensor, Motor, UltrasonicSensor
from pybricks.tools import Matrix, StopWatch, multitask, run_task, wait

hub = InventorHub()
PORTS = {"A": Port.A, "B": Port.B}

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

# Pybricks cannot play the recorded sounds of the LEGO app, so these short
# melodies replace them: (frequency, milliseconds), 0 = silence.
SOUNDS = {
    "Yipee": [(660, 90), (880, 90), (1100, 90), (1320, 220)],
    "Chuckle": [(600, 70), (0, 40), (550, 70), (0, 40), (600, 70), (0, 40), (500, 120)],
    "Play": [(523, 100), (659, 100), (784, 200)],
    "Slam Dunk": [(523, 100), (659, 100), (784, 100), (1047, 100), (1319, 400)],
    "Explosion": [(300, 50), (220, 60), (160, 80), (120, 120), (90, 250)],
    "Fire": [(1000, 50), (700, 50), (400, 50), (200, 150)],
    "Dizzy": [(800, 80), (700, 80), (850, 80), (650, 80), (750, 80), (600, 80), (700, 80), (500,
        200)],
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


def display_off():
    global animation_job, animation
    animation_job += 1
    animation = None
    hub.display.off()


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


def stick(side, axis):
    x, y = gamepad.joystick_left() if side == "left" else gamepad.joystick_right()
    return x if axis == "x" else y


def stick_direction(side, direction):
    x, y = stick(side, "x"), stick(side, "y")
    return {"up": y > 30, "down": y < -30, "left": x < -30, "right": x > 30, "released": x == 0 and y == 0}[direction]


switch_on = False


async def switch_task():
    """The MENU button works as the switch of the remote control."""
    global switch_on
    before = False
    while True:
        now = pad_button(Button.MENU)
        if now and not before:
            switch_on = not switch_on
        before = now
        await wait(20)


async def sensors_ready():
    await wait(50)
    while None in sensor_values.values():
        await wait(5)


# ---------- Program ----------

motors = {name: LegoMotor(port) for name, port in (
    ("C", Port.C), ("D", Port.D), ("E", Port.E))}
gamepad = connect_gamepad()


async def stack_1():
    await play_sound_wait("Yipee")
    center_light(0)
    distance_lights("A", 100, 100, 0, 0)
    motor_speed("C", 30)
    await motor_go_to("C", 0)


async def stack_2():
    await play_sound_wait("Chuckle")


async def stack_3():
    await play_sound_wait("Play")


async def stack_4():
    await play_sound_wait("Yipee")


async def stack_5():
    # Use the Switch to toggle turbo mode.
    motor_speed("E", 80)


async def stack_6():
    motor_speed("E", 25)


async def stack_7():
    animate(FORWARD, 10, True)
    motor_start("E", 1)


async def stack_8():
    animate(BACKWARD, 10, True)
    motor_start("E", -1)


async def stack_9():
    await motor_go_to("D", 330)


async def stack_10():
    await motor_go_to("D", 30)


async def stack_11():
    await motor_go_to("D", 0)


async def stack_12():
    broadcast("stop")


async def stack_13():
    display_off()
    motor_stop("E")


async def stack_14():
    # When Salamoot detects something, it will shake its head.
    await motor_turn("C", -30)
    await motor_turn("C", 60)
    await motor_go_to("C", 0)


async def stack_15():
    center_light(9)
    await play_sound_wait("Slam Dunk")


async def stack_16():
    center_light(3)
    await play_sound_wait("Explosion")


async def stack_17():
    center_light(7)
    await play_sound_wait("Fire")


async def stack_18():
    center_light(5)
    await play_sound_wait("Dizzy")


async def stack_19():
    center_light(0)


async def stacks():
    await sensors_ready()
    await multitask(
        stack_1(),
        when(lambda: pad_button(Button.A), stack_2),
        when(lambda: pad_button(Button.B), stack_3),
        when(lambda: pad_button(Button.X), stack_4),
        when(lambda: switch_on, stack_5),
        when(lambda: not switch_on, stack_6),
        when(lambda: stick_direction("left", "up"), stack_7),
        when(lambda: stick_direction("left", "down"), stack_8),
        when(lambda: stick_direction("left", "left"), stack_9),
        when(lambda: stick_direction("left", "right"), stack_10),
        when(lambda: -10 <= stick("left", "x") <= 10, stack_11),
        when(lambda: stick_direction("left", "released"), stack_12, True),
        when_message("stop", stack_13),
        when(lambda: distance("A") < 15, stack_14),
        when(lambda: color("B") == 9, stack_15),
        when(lambda: color("B") == 3, stack_16),
        when(lambda: color("B") == 7, stack_17),
        when(lambda: color("B") == 5, stack_18),
        when(lambda: not 3 <= color("B") <= 9, stack_19))


async def main():
    # The program ends when all its stacks end. The other tasks only help.
    await multitask(
        stacks(),
        color_task("B", True, False),
        distance_task("A"),
        display_task(),
        sound_task(),
        switch_task(),
        race=True)


run_task(main())
