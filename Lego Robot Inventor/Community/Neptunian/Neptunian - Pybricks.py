"""
Neptunian

Pybricks version of the LEGO MINDSTORMS Robot Inventor (51515) program.
Translated automatically from the original word blocks. TEST VERSION: checked in a
simulator, not yet on a real robot.

Ports   B: motor,  C: motor,  D: motor,  E: distance sensor,  F: motor

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import InventorHub
from pybricks.parameters import Button, Color, Port, Stop
from pybricks.pupdevices import Motor, UltrasonicSensor
from pybricks.tools import Matrix, StopWatch, multitask, run_task, wait
from urandom import randint, uniform

hub = InventorHub()
PORTS = {"E": Port.E}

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
    "Horn": [(392, 250), (0, 60), (392, 450)],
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


def motor_speed(ports, speed):
    for port in ports:
        motors[port].speed = clamp(speed, -100, 100)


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


async def motor_run_time(ports, time, direction=1, speed=None):
    await multitask(*[
        motors[p].run_time(time, direction * (motors[p].speed if speed is None else speed))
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


def move_start_tank(left, right):
    motors[move_ports[0]].start(-left)
    motors[move_ports[1]].start(right)


def move_start(steering=0, speed=None):
    move_start_tank(*steer(steering, move_default_speed if speed is None else speed))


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


def button(name):
    return name in hub.buttons.pressed()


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
    ("B", Port.B), ("C", Port.C), ("D", Port.D), ("F", Port.F))}

distance_ = 0


async def stack_1():
    # This Code gets Neptunian ready to play.
    move_motors("DC")
    motor_speed("BF", 100)
    motor_power("BF", 45)
    await wait(200)

    async def side_1a():
        await wait_until(lambda: motor_actual_speed("B") < 5)
        motor_stop("B")

    async def side_1b():
        await wait_until(lambda: motor_actual_speed("F") < 5)
        motor_stop("F")

    await multitask(side_1a(), side_1b())
    motor_set_position("BF", 0)
    broadcast("start")


async def stack_2():
    global distance_
    await stop_other_stacks(stack_2)
    distance_ = 0
    distance_lights("E", 0, 0, 0, 0)
    center_light(3)
    show("9000990009900099000909990")
    while True:
        await wait_until(lambda: distance("E") < 10)
        await motor_turn("F", -90)
        await wait(1000)
        await wait_until(lambda: distance("E") < 10)
        await motor_go_to_relative("F", 0, 100)
        await wait(1000)


async def stack_3():
    global distance_
    if distance_ == 0:
        await wait_until(lambda: not button(Button.RIGHT))
        await stop_other_stacks(stack_3)

        async def side_2a():
            global distance_
            await motor_go_to_relative("F", 0, 100)
            distance_ = 200
            show("9909999099000009000909990")
            distance_lights("E", 100, 100, 100, 100)
            move_speed(20)
            while True:
                if randint(1, 2) == 1:
                    move_start(-100)
                else:
                    move_start(100)
                await seconds(uniform(0.1, 0.5))
                await wait(1)

        async def side_2b():
            global distance_
            await wait_until(lambda: button(Button.RIGHT))
            broadcast("start")

        await multitask(side_2a(), side_2b())


async def stack_4():
    global distance_
    if distance_ == 0:
        await wait_until(lambda: not button(Button.LEFT))
        await stop_other_stacks(stack_4)

        async def side_3a():
            global distance_
            await motor_go_to_relative("F", 0, 100)
            distance_ = distance("E")
            animate(SPINNING, 8, True)
            distance_lights("E", 100, 100, 100, 100)
            move_speed(45)
            while True:
                if distance("E") > distance_ / 3.33:
                    move_start(0)
                if distance("E") < distance_ / 3.33 or distance_ < 40:
                    if randint(1, 2) == 1:
                        await move(180, "degrees", -100)
                    else:
                        await move(180, "degrees", 100)
                    distance_ = distance("E")
                await wait(1)

        async def side_3b():
            global distance_
            await wait_until(lambda: button(Button.LEFT))
            broadcast("start")

        await multitask(side_3a(), side_3b())


async def stack_5():
    # When something gets close to the Distance Sensor, Neptunian will react.
    await stop_other_stacks(stack_5)
    await write(3)
    await play_sound_wait("Horn")
    await write(2)
    await play_sound_wait("Horn")
    await write(1)
    await play_sound_wait("Horn")
    await write(0)
    await motor_turn("F", -90)
    await motor_run_time("B", 0.5, -1)
    await motor_go_to_relative("BF", 0, 100)
    broadcast("start")


async def stacks():
    await sensors_ready()
    await multitask(
        stoppable(stack_1),
        when_message("start", stack_2),
        when(lambda: button(Button.RIGHT), stack_3),
        when(lambda: button(Button.LEFT), stack_4),
        when(lambda: distance("E") < distance_ / 6.66, stack_5))


async def main():
    # The program ends when all its stacks end. The other tasks only help.
    await multitask(
        stacks(),
        distance_task("E"),
        display_task(),
        sound_task(),
        race=True)


run_task(main())
