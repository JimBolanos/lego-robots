"""
Balancing Bot I

Pybricks version of the LEGO MINDSTORMS Robot Inventor (51515) program.
Translated automatically from the original word blocks. TEST VERSION: checked in a
simulator, not yet on a real robot.

Ports   A: distance sensor,  C: motor,  D: motor

Uses the radio to talk to other hubs that run a program with the same signals.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import InventorHub
from pybricks.parameters import Axis, Color, Port, Stop
from pybricks.pupdevices import Motor, UltrasonicSensor
from pybricks.tools import Matrix, StopWatch, multitask, run_task, wait
from umath import copysign, floor
from urandom import randint

RADIO_CHANNEL = 51    # must be the same on all the hubs
SIGNALS = ["command", "connect"]
try:
    from pybricks.messaging import BLERadio    # Pybricks 4.0 or newer
    hub = InventorHub()
    radio = BLERadio(broadcast_channel=RADIO_CHANNEL, observe_channels=[RADIO_CHANNEL])
except ImportError:
    hub = InventorHub(broadcast_channel=RADIO_CHANNEL, observe_channels=[RADIO_CHANNEL])
    radio = hub.ble
PORTS = {"A": Port.A}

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


def same(a, b):
    """Compare numbers as numbers and anything else as text."""
    try:
        return float(a) == float(b)
    except ValueError:
        return text(a).lower() == text(b).lower()


def item(index, items):
    index = int(index)
    return items[index - 1] if 1 <= index <= len(items) else ""


def item_number(value, items):
    for i, other in enumerate(items):
        if same(value, other):
            return i + 1
    return 0


def delete_item(index, items):
    if 1 <= index <= len(items):
        items.pop(int(index) - 1)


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


def move_start_tank_power(left, right):
    motors[move_ports[0]].start_power(-left)
    motors[move_ports[1]].start_power(right)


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


def note(key):
    """Frequency of a piano key (60 = middle C)."""
    return round(440 * 2 ** ((num(key) - 69) / 12))


async def beep_for(key, time):
    play_notes([(note(key), max(10, int(time * 1000)))])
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


# Hub tilt with the signs of the LEGO app. If your robot reacts the wrong way
# around, change the sign here.


def pitch():
    return -hub.imu.tilt()[0]


def rate_x():
    return -hub.imu.angular_velocity(Axis.Y)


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


radio_id = randint(1, 30000)
radio_sent = 0
radio_queue = []
radio_seen = {}
signals = {}           # signal: last value received
signal_count = {}      # signal: times received


async def radio_task():
    """Exchanges signals with the other hubs."""
    clock = StopWatch()
    active = False
    while True:
        if radio_queue and (not active or clock.time() > 120):
            await radio.broadcast(radio_queue.pop(0))
            clock.reset()
            active = True
        elif active and clock.time() > 1500:
            await radio.broadcast(None)
            active = False
        data = radio.observe(RADIO_CHANNEL)
        if isinstance(data, (tuple, list)) and len(data) == 4:
            sender, number, signal, value = data
            if sender != radio_id and radio_seen.get(sender) != number and 0 <= signal < len(SIGNALS):
                radio_seen[sender] = number
                signal = SIGNALS[signal]
                signals[signal] = value
                signal_count[signal] = signal_count.get(signal, 0) + 1
        await wait(20)


def send_signal(signal, value):
    global radio_sent
    radio_sent += 1
    if isinstance(value, str):
        value = value[:12]
    signal = SIGNALS.index(signal)
    for i, waiting in enumerate(radio_queue):
        if waiting[2] == signal:       # not sent yet: send the newest value
            radio_queue.pop(i)
            break
    radio_queue.append((radio_id, radio_sent, signal, value))


def signal(name):
    """Last value received with a signal."""
    return signals.get(name, 0)


async def sensors_ready():
    await wait(50)
    while None in sensor_values.values():
        await wait(5)


# ---------- Program ----------

motors = {name: LegoMotor(port) for name, port in (
    ("C", Port.C), ("D", Port.D))}

gyro_angle = 0
balance_power = 0
motor_speed_ = 0
motor_angle = 0
gyro_speed = 0
busy_time = 0
motor_difference = 0
left_power = 0
right_power = 0
steering_angle = 0
steering_power = 0
steering = 0
speed = 0
motor_angle_target = 0
motor_angle_error = 0
command = 0
light = 0
get_up = 0
angle_buffer = []
lights = []


async def initialize_variables():
    global busy_time, gyro_angle, motor_angle_target, steering_angle
    busy_time = 0.025
    gyro_angle = pitch() - 42.5
    steering_angle = 0
    motor_angle_target = gyro_angle * -5
    angle_buffer.clear()
    for _ in range(7):
        angle_buffer.append(0)
        await wait(1)
    lights.clear()


async def update_command():
    global command, light, speed, steering
    # Balancing Bot receives the commands from the Controller here.
    command = signal("command")
    if num(command) > 0:
        steering = floor((num(command) % 256 - 128) * 1.5)
        speed = (floor(num(command) / 256) % 256 - 128) * 2
        light = floor(num(command) / 65536) - 128
        await set_lights(light)


async def set_lights(intensity):
    if item_number(num(intensity) - 1, lights) == 0:
        if len(lights) == 0:
            center_light(3)
            send_signal("connect", 1)
        lights.clear()
        for _ in range(4):
            lights.append(num(intensity) - 1)
            await wait(1)
        distance_lights("A", *lights)


async def update_motor_angles(left_angle, right_angle):
    global motor_angle, motor_angle_error, motor_angle_target, motor_difference, motor_speed_
    motor_angle = num(right_angle) - num(left_angle)
    motor_difference = num(left_angle) + num(right_angle)
    motor_speed_ = (motor_angle - num(item(1, angle_buffer))) / 0.224
    delete_item(1, angle_buffer)
    angle_buffer.append(motor_angle)
    motor_angle_target += speed * 0.2
    motor_angle_error = motor_angle - motor_angle_target


async def update_motor_powers(steering_):
    global left_power, right_power, steering_angle, steering_power
    steering_angle += num(steering_) * 0.1
    steering_power = (motor_difference - steering_angle) * 0.2
    left_power = balance_power + steering_power
    right_power = balance_power - steering_power
    left_power += copysign(9, left_power)
    right_power += copysign(9, right_power)


async def stack_1():
    move_motors("DC")
    broadcast("start")


async def stack_2():
    global command, speed, steering
    command = 0
    speed = 0
    steering = 0
    await wait(4000)
    distance_lights("A", 100, 100, 100, 100)
    while True:
        await update_command()
        # Balancing Bot will balance and drive in circles while avoiding obstacles if no
        # control commands are received.
        if same(command, 0):
            if distance("A") < 40:
                speed = -40
                steering = 50
                await wait(2000)
            else:
                speed = 75
                steering = 28
        await wait(200)


async def stack_3():
    while True:
        show("9909999099000009000909990")
        await seconds(randint(3, 8))
        show("0000099099000009000909990")
        await wait(500)


async def stack_4():
    while True:
        if speed < -10:
            await beep_for(96, 0.4)
            await wait(600)
        else:
            await wait(500)
        await wait(1)


async def stack_5():
    global balance_power, busy_time, gyro_angle, gyro_speed
    # This Code Stack controls the balance of Balancing Bot. If it falls, you can help it
    # back up by hand or with the Controller.
    await initialize_variables()
    motor_set_position("CD", 0)
    while True:
        reset_timer()
        gyro_speed = rate_x()
        gyro_angle += gyro_speed * 0.032
        await update_motor_angles(motor_position("D"), motor_position("C"))
        balance_power = gyro_speed * 0.0325 + gyro_angle * 6.5 + motor_speed_ * 0.0455 + motor_angle_error * 0.0195
        if abs(balance_power) > 175:
            await stop_other_stacks(stack_5)
            broadcast("fallen")
            return
        await update_motor_powers(steering)
        move_start_tank_power(left_power, right_power)
        busy_time = 0.995 * busy_time + 0.005 * timer()
        await seconds(0.032 - busy_time)
        await wait(1)


async def stack_6():
    global speed, steering
    show("9909999099000000999090009")
    while not (40 <= pitch() <= 45):
        await update_command()
        if same(command, 0):
            speed = 0
            steering = 0
        else:
            move_start_tank_power((speed - steering) / 1.5, (speed + steering) / 1.5)
        await wait(1)
    await stop_other_stacks(stack_6)
    broadcast("start")


async def stack_7():
    await wait_until(lambda: light == 0)
    await wait_until(lambda: light > 60)
    await stop_other_stacks(stack_7)
    broadcast("start")


async def stacks():
    await sensors_ready()
    await multitask(
        stoppable(stack_1),
        when_message("start", stack_2),
        when_message("start", stack_3),
        when_message("start", stack_4),
        when_message("start", stack_5),
        when_message("fallen", stack_6),
        when_message("fallen", stack_7))


async def main():
    # The program ends when all its stacks end. The other tasks only help.
    await multitask(
        stacks(),
        distance_task("A"),
        sound_task(),
        radio_task(),
        race=True)


run_task(main())
