"""
Blast - Guard my room

Pybricks version of the LEGO MINDSTORMS Robot Inventor (51515) program.
Translated automatically from the original word blocks. TEST VERSION: checked in a
simulator, not yet on a real robot.

Ports   A: motor,  B: motor,  C: motor,  D: motor,  F: distance sensor

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import InventorHub
from pybricks.parameters import Axis, Color, Port, Side, Stop
from pybricks.pupdevices import Motor, UltrasonicSensor
from pybricks.tools import Matrix, StopWatch, multitask, run_task, wait
from umath import sqrt

hub = InventorHub()
PORTS = {"F": Port.F}

SCANNING = [
    "0000000000567890000000000",
    "0000000000456980000000000",
    "0000000000349870000000000",
    "0000000000298760000000000",
    "0000000000987650000000000",
    "0000000000896540000000000",
    "0000000000789430000000000",
    "0000000000678920000000000",
]

CROSSHAIR = [
    "0090006960990990696000900",
    "0090006960990990696000900",
    "0090006960990990696000900",
    "0090006960990990696000900",
]

SHUT_DOWN = [
    "0000000000999990000000000",
    "0000000000899980000000000",
    "0000000000789870000000000",
    "0000000000679760000000000",
    "0000000000569650000000000",
    "0000000000458540000000000",
    "0000000000148410000000000",
    "0000000700179710070000000",
    "0000000800189810080000000",
    "0000000700179710070000000",
    "0000000000109010000000000",
    "0000000000109010000000000",
    "0000000000108010000000000",
    "0000000000108010000000000",
    "0000000000107010000000000",
    "0000000000106010000000000",
    "0000000000105010000000000",
    "0000000000101010000000000",
    "0000000000000000000000000",
]

# Pybricks cannot play the recorded sounds of the LEGO app, so these short
# melodies replace them: (frequency, milliseconds), 0 = silence.
SOUNDS = {
    "Scanning": [(700, 80), (900, 80), (1100, 80), (900, 80), (700, 80), (0, 80), (700, 80),
        (900, 80), (1100, 80), (900, 80)],
    "Target Acquired": [(1200, 80), (0, 60), (1200, 80), (0, 60), (1600, 250)],
    "Laser": [(2000, 30), (1700, 30), (1400, 30), (1100, 30), (800, 30), (500, 50)],
    "Shut Down": [(784, 150), (659, 150), (523, 150), (392, 350)],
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


def motor_actual_speed(port):
    """Measured speed in %."""
    m = motors[port].motor
    return round(m.speed() * 100 / SPEED_100) if m else 0


async def motor_turn(ports, degrees, speed=None):
    await multitask(*[
        motors[p].turn(degrees, motors[p].speed if speed is None else speed)
        for p in ports])


async def motor_run_time(ports, time, direction=1, speed=None):
    await multitask(*[
        motors[p].run_time(time, direction * (motors[p].speed if speed is None else speed))
        for p in ports])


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


def move_stop():
    for port in move_ports:
        motors[port].stop()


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


yaw_angle = 0


async def yaw_task():
    """Measures the turn around the vertical, however the hub is mounted."""
    global yaw_angle
    axes = (Axis.X, Axis.Y, Axis.Z)
    clock = StopWatch()
    while True:
        up = [hub.imu.acceleration(axis) for axis in axes]
        rate = [hub.imu.angular_velocity(axis) for axis in axes]
        size = sqrt(sum([u * u for u in up])) or 1
        time = clock.time()
        clock.reset()
        yaw_angle -= sum([u * r for u, r in zip(up, rate)]) / size * time / 1000
        await wait(5)


def yaw():
    """Turn angle, clockwise is positive, -180 to 179."""
    return (yaw_angle + 180) % 360 - 180


def reset_yaw():
    global yaw_angle
    yaw_angle = 0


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


async def sensors_ready():
    await wait(50)
    while None in sensor_values.values():
        await wait(5)


async def calibrate_blast():
    """Moves the arms and the head to their home position."""
    reset_timer()
    motor_power("D", 100)
    await wait_until(lambda: (1 < motor_actual_speed("D") < 50 and timer() > 0.3) or timer() > 3)
    motor_stop("D")
    await wait(200)
    reset_yaw()
    motor_start("D", 1, -50)
    reset_timer()
    await wait_until(lambda: yaw() < -42 or timer() > 2)
    motor_stop("D")
    await wait(200)
    motor_set_position("D", 0)


# ---------- Program ----------

motors = {name: LegoMotor(port) for name, port in (
    ("A", Port.A), ("B", Port.B), ("C", Port.C), ("D", Port.D))}


async def stack_1():
    center_light(9)
    hub.display.orientation(Side.RIGHT)
    animate(SCANNING, 5, True)
    await calibrate_blast()
    move_motors("CA")
    move_speed(10)
    motor_speed("D", 100)
    # Changing the value here will change the angle of the shots.
    await motor_turn("D", 648)
    # This loop determines the scanning pattern.
    while True:
        play_sound("Scanning")
        distance_lights("F", 0, 0, 100, 100)
        await move(6, "cm", -100)
        play_sound("Scanning")
        distance_lights("F", 100, 100, 0, 0)
        await move(6, "cm", 100)
        await wait(1)


async def stack_2():
    await wait(5000)
    # Change this value to change the scanning distance.
    await wait_until(lambda: distance("F") < 40)
    await stop_other_stacks(stack_2)
    move_stop()
    distance_lights("F", 100, 100, 100, 100)
    animate(CROSSHAIR, 2, False)
    await play_sound_wait("Target Acquired")
    await motor_turn("D", -1080)
    play_sound("Laser")
    await motor_run_time("B", 0.4)
    play_sound("Laser")
    await motor_turn("B", -130)
    await motor_turn("B", 60)
    await wait(1000)
    await motor_turn("D", 540)
    animate(SHUT_DOWN, 6, False)
    await play_sound_wait("Shut Down")
    await wait(2000)
    raise SystemExit


async def stacks():
    await sensors_ready()
    await multitask(
        stoppable(stack_1),
        stoppable(stack_2))


async def main():
    # The program ends when all its stacks end. The other tasks only help.
    await multitask(
        stacks(),
        distance_task("F"),
        display_task(),
        sound_task(),
        yaw_task(),
        race=True)


run_task(main())
