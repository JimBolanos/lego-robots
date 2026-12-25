"""
Course Bot

Pybricks version of the LEGO MINDSTORMS Robot Inventor (51515) program.
Translated automatically from the original word blocks. TEST VERSION: checked in a
simulator, not yet on a real robot.

Ports   C: distance sensor,  D: color sensor,  E: motor,  F: motor

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import InventorHub
from pybricks.parameters import Color, Port, Stop
from pybricks.pupdevices import ColorSensor, Motor, UltrasonicSensor
from pybricks.tools import Matrix, StopWatch, multitask, run_task, wait
from umath import atan2, degrees, sqrt

hub = InventorHub()
PORTS = {"C": Port.C, "D": Port.D}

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

INPUT = [
    "0000000000009000000000000",
    "0000007070009000707000000",
    "9000909990099900999090009",
    "9090909990999990999090909",
    "9090909990990990999090909",
    "9090909090900090909090909",
    "9090900000900090000090909",
    "0000000000000000000000000",
]

# Pybricks cannot play the recorded sounds of the LEGO app, so these short
# melodies replace them: (frequency, milliseconds), 0 = silence.
SOUNDS = {
    "Success Chime": [(784, 120), (988, 120), (1175, 120), (1568, 300)],
    "Error": [(220, 200), (0, 80), (220, 350)],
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


def hypot(a, b):
    return sqrt(a * a + b * b)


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


def motor_set_position(ports, position=0):
    for port in ports:
        motors[port].zero = motors[port].angle() - position


def motor_position(port):
    """Relative position in degrees."""
    return motors[port].angle() - motors[port].zero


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


def move_succeeded():
    """False if the last movement was interrupted by a stall."""
    return motors[move_ports[0]].ok and motors[move_ports[1]].ok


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


async def animate_wait(frames, fps, loop):
    animate(frames, fps, False)
    job = animation_job
    while animation_busy and job == animation_job:
        await wait(5)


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


def reflection(port):
    return sensor_values["reflection " + port]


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


timer_clock = StopWatch()


def timer():
    return timer_clock.time() / 1000


def reset_timer():
    timer_clock.reset()


# Hub tilt with the signs of the LEGO app. If your robot reacts the wrong way
# around, change the sign here.


def pitch():
    return -hub.imu.tilt()[0]


def roll():
    return hub.imu.tilt()[1]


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
    ("E", Port.E), ("F", Port.F))}

roll_ = 0
pitch_ = 0
turns = 0
time = 0
angle = 0
finish = 0


async def stack_1():
    distance_lights("C", 100, 100, 100, 100)
    move_motors("EF")
    move_speed(30)
    broadcast("start")


async def stack_2():
    global finish
    finish = max(20, reflection("D") - 50)
    # Course Bot will stop when the Color Sensor detects the finish line.
    await wait_until(lambda: reflection("D") < finish)
    await stop_other_stacks(stack_2)
    center_light(3)
    for _ in range(10):
        await play_sound_wait("Success Chime")
        await write(turns)


async def stack_3():
    global time, turns
    turns = 0
    while True:
        center_light(5)
        await beep_for(80, 0.2)
        await write(turns)
        await wait(2000)
        # Tilt Course Bot in any direction to enter the next command.
        await broadcast_wait("command")
        center_light(9)
        await beep_for(108, 0.2)
        animate(FORWARD, 10, True)
        motor_set_position("E", 0)
        await move(angle * 2.5, "degrees", 100)
        turns += 1
        if move_succeeded():
            await move(motor_position("E"), "degrees", 100)
        else:
            reset_timer()
            await move(time, "seconds")
            # This uses the timer to return to the last position when an obstacle is detected.
            if move_succeeded():
                time = timer()
                await move(450, "degrees", 100)
                await move(time, "seconds")
        display_off()


async def stack_4():
    global angle, pitch_, roll_, time
    while not (hypot(roll(), pitch()) > 3):
        await animate_wait(INPUT, 10, False)
        await beep_for(72, 0.2)
    show("0000009090009000909000000")
    await beep_for(80, 0.2)
    await wait(500)
    roll_ = roll()
    pitch_ = pitch()
    if abs(roll_) < 2:
        roll_ = 0
    if abs(pitch_) < 3:
        pitch_ = 0
    angle = degrees(atan2(roll_, pitch_ * -1))
    time = max(1, hypot(roll_, pitch_ * 0.5))
    show("0000009990099900999000000")
    await beep_for(90, 0.2)
    await wait(500)


async def stack_5():
    await move(0, "seconds", 0, -move_default_speed)
    await play_sound_wait("Error")
    await wait(3000)


async def stacks():
    await sensors_ready()
    await multitask(
        stoppable(stack_1),
        when_message("start", stack_2),
        when_message("start", stack_3),
        when_message("command", stack_4),
        when(lambda: distance("C") < 10, stack_5))


async def main():
    # The program ends when all its stacks end. The other tasks only help.
    await multitask(
        stacks(),
        color_task("D", False, True),
        distance_task("C"),
        display_task(),
        sound_task(),
        race=True)


run_task(main())
