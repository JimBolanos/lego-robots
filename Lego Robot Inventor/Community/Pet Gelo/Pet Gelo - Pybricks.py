"""
Pet Gelo

Pybricks version of the LEGO MINDSTORMS Robot Inventor (51515) program.
Translated automatically from the original word blocks. TEST VERSION: checked in a
simulator, not yet on a real robot.

Ports   A: motor,  B: motor,  C: motor,  D: motor,  E: distance sensor,  F: color sensor

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import InventorHub
from pybricks.parameters import Axis, Color, Port, Stop
from pybricks.pupdevices import ColorSensor, Motor, UltrasonicSensor
from pybricks.tools import Matrix, StopWatch, multitask, run_task, wait
from urandom import randint

hub = InventorHub()
PORTS = {"E": Port.E, "F": Port.F}

# Pybricks cannot play the recorded sounds of the LEGO app, so these short
# melodies replace them: (frequency, milliseconds), 0 = silence.
SOUNDS = {
    "Slam Dunk": [(523, 100), (659, 100), (784, 100), (1047, 100), (1319, 400)],
    "Bowling": [(220, 120), (233, 120), (247, 120), (262, 120), (277, 250)],
    "Explosion": [(300, 50), (220, 60), (160, 80), (120, 120), (90, 250)],
    "Celebrate": [(523, 120), (659, 120), (784, 120), (1047, 200), (784, 100), (1047, 350)],
    "Goal": [(784, 150), (784, 150), (784, 150), (1047, 600)],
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


def move_start_tank(left, right):
    motors[move_ports[0]].start(-left)
    motors[move_ports[1]].start(right)


def move_start(steering=0, speed=None):
    move_start_tank(*steer(steering, move_default_speed if speed is None else speed))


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


async def sensors_ready():
    await wait(50)
    while None in sensor_values.values():
        await wait(5)


GELO_LEGS = {          # position of motors A, B, C and D
    "walking": (270, 270, 90, 90),
    "turningLeft": (270, 45, 90, 315),
    "turningRight": (135, 270, 225, 90),
    "trick": (90, 270, 50, 310)}


async def gelo_legs(position):
    """Moves the four legs to a starting position."""
    legs = GELO_LEGS[position]
    if position == "walking":
        await motor_go_to("CD", 90)
        await motor_go_to("AB", 270)
        return
    for port, angle, trick in zip("ABCD", legs, ("clockwise", "counterclockwise") * 2):
        await motor_go_to(port, angle, trick if position == "trick" else "shortest")


def gelo_speed(speed):
    speed = clamp(speed, -100, 100)
    move_speed(0 if speed == 0 else round(speed * 0.3 + (30 if speed > 0 else -30)))


def gelo_start(speed=None):
    for ports in ("AB", "CD"):
        move_motors(ports)
        move_start(0, speed)


def gelo_stop():
    for ports in ("AB", "CD"):
        move_motors(ports)
        move_stop()


async def gelo_walk(direction, time):
    if direction == "forward" or direction == "back":
        await gelo_legs("walking")
        if direction == "forward":
            gelo_start()
        else:
            for ports in ("BA", "DC"):
                move_motors(ports)
                move_start()
    else:
        await gelo_legs("turningLeft" if direction == "counterclockwise" else "turningRight")
        gelo_start(50)
    await seconds(time)
    gelo_stop()


# ---------- Program ----------

motors = {name: LegoMotor(port) for name, port in (
    ("A", Port.A), ("B", Port.B), ("C", Port.C), ("D", Port.D))}


async def stack_1():
    distance_lights("E", 0, 0, 0, 0)
    gelo_speed(75)
    broadcast("go")


async def stack_2():
    center_light(0)
    show("9909999099000009000909990")
    while True:
        await gelo_walk("forward", 0.5)
        gelo_start()
        # This value sets the distance at which Gelo sees obstacles.
        await wait_until(lambda: distance("E") / 2 < 20)
        if randint(1, 2) == 1:
            await gelo_walk("counterclockwise", 4)
        else:
            await gelo_walk("clockwise", 4)


async def stack_3():
    await wait(10000)
    await stop_other_stacks(stack_3)
    gelo_stop()
    await play_sound_wait("Slam Dunk")
    # This Code determines what Gelo needs.
    await broadcast_wait(text(randint(1, 4)))
    broadcast("go")


async def stack_4():
    center_light(1)
    show("0909099999999990999000900")
    await wait_until(lambda: tapped())
    play_sound("Bowling")
    await motor_go_to("ABCD", 0)
    await motor_go_to("ABCD", 180)


async def stack_5():
    center_light(9)
    show("0999096669969699666909990")
    await wait_until(lambda: color("F") == 9)
    play_sound("Explosion")
    for _ in range(2):
        await motor_go_to("ABCD", 0)
        await motor_go_to("ABCD", 180)
        await wait(1)


async def stack_6():
    center_light(10)
    show("0000004560463539999909990")
    await wait_until(lambda: color("F") == 10)
    play_sound("Celebrate")
    await motor_turn("A", 720)
    await motor_turn("B", -720)


async def stack_7():
    center_light(4)
    show("0000077077999997707700000")
    await wait_until(lambda: color("F") == 4)
    play_sound("Goal")
    await motor_turn("C", 720)
    await motor_turn("D", -720)


async def stacks():
    await sensors_ready()
    await multitask(
        stoppable(stack_1),
        when_message("go", stack_2),
        when_message("go", stack_3),
        when_message("1", stack_4),
        when_message("2", stack_5),
        when_message("3", stack_6),
        when_message("4", stack_7))


async def main():
    # The program ends when all its stacks end. The other tasks only help.
    await multitask(
        stacks(),
        color_task("F", True, False),
        distance_task("E"),
        sound_task(),
        tap_task(),
        race=True)


run_task(main())
