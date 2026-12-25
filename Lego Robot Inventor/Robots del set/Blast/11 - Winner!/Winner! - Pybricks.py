"""
Blast - Winner!

Pybricks version of the LEGO MINDSTORMS Robot Inventor (51515) program.
Translated automatically from the original word blocks. TEST VERSION: checked in a
simulator, not yet on a real robot.

Ports   A: motor,  C: motor,  D: motor,  E: color sensor

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import InventorHub
from pybricks.parameters import Axis, Color, Port, Side, Stop
from pybricks.pupdevices import ColorSensor, Motor
from pybricks.tools import Matrix, StopWatch, multitask, run_task, wait
from umath import radians, sin, sqrt

hub = InventorHub()
PORTS = {"E": Port.E}

EQUALIZER = [
    "1111118111177176661655555",
    "1910018108771776616655555",
    "1110918108771776616655555",
    "1911118181771716666155555",
    "1119118181177716666655555",
    "1191118818177771666655555",
    "1191111818177776666655555",
    "9111181181717716666655555",
    "1119181181711716166155555",
    "1111111181711716166655555",
    "1111111181717776166655555",
    "1191111818177176666655555",
    "1191911818117171166615555",
    "1911118181171776666655555",
]

# Pybricks cannot play the recorded sounds of the LEGO app, so these short
# melodies replace them: (frequency, milliseconds), 0 = silence.
SOUNDS = {
    "Whirl": [(400, 50), (500, 50), (600, 50), (700, 50), (800, 50), (700, 50), (600, 50), (500,
        50), (400, 80)],
    "Scanning": [(700, 80), (900, 80), (1100, 80), (900, 80), (700, 80), (0, 80), (700, 80),
        (900, 80), (1100, 80), (900, 80)],
    "Laugh": [(700, 80), (0, 50), (700, 80), (0, 50), (650, 80), (0, 50), (600, 80), (0, 50),
        (550, 150)],
    "Affirmative": [(880, 90), (0, 40), (880, 90)],
}

# ---------- Helpers that work like the LEGO blocks ----------

SPEED_100 = 1000      # motor speed in deg/s that equals 100 % in the LEGO app
CM_PER_TURN = 17.5    # distance of one wheel rotation, same as the LEGO app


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


def motor_actual_speed(port):
    """Measured speed in %."""
    m = motors[port].motor
    return round(m.speed() * 100 / SPEED_100) if m else 0


async def motor_turn(ports, degrees, speed=None):
    await multitask(*[
        motors[p].turn(degrees, motors[p].speed if speed is None else speed)
        for p in ports])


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


def move_start_tank_power(left, right):
    motors[move_ports[0]].start_power(-left)
    motors[move_ports[1]].start_power(right)


def move_start_power(steering, power):
    move_start_tank_power(*steer(steering, power))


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


def play_sound(name):
    play_notes(SOUNDS[name])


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
    ("A", Port.A), ("C", Port.C), ("D", Port.D))}


async def stack_1():
    center_light(0)
    hub.display.orientation(Side.RIGHT)
    animate(EQUALIZER, 5, True)
    await calibrate_blast()
    move_motors("CA")
    move_speed(80)
    while True:
        while not (color("E") > 1):
            move_start_power(0, sin(radians(timer() * 360)) * 35)
            await wait(1)
        # Each move is activated by a different color. This block broadcasts the color seen by
        # Blast to the other Code Stacks.
        await broadcast_wait(text(color("E")))
        center_light(0)
        await wait(1)


async def stack_2():
    center_light(3)
    play_sound("Whirl")
    await move(35, "cm", -100)


async def stack_3():
    center_light(5)
    play_sound("Scanning")
    move_stop()
    for _ in range(6):
        await motor_turn("A", -90)
        await motor_turn("C", 90)
        await wait(1)


async def stack_4():
    center_light(7)
    play_sound("Laugh")
    for _ in range(3):
        await move(6, "cm", -100)
        await move(6, "cm", 100)
        await wait(1)


async def stack_5():
    center_light(9)
    play_sound("Affirmative")
    move_stop()
    await motor_go_to_relative("D", 600, 100)
    await motor_go_to_relative("D", -600, 100)
    await motor_go_to_relative("D", 0, 100)


async def stacks():
    await sensors_ready()
    await multitask(
        stack_1(),
        when_message("3", stack_2),
        when_message("5", stack_3),
        when_message("7", stack_4),
        when_message("9", stack_5))


async def main():
    # The program ends when all its stacks end. The other tasks only help.
    await multitask(
        stacks(),
        color_task("E", True, False),
        display_task(),
        sound_task(),
        yaw_task(),
        race=True)


run_task(main())
