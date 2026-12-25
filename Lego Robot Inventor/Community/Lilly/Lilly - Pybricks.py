"""
Lilly

Pybricks version of the LEGO MINDSTORMS Robot Inventor (51515) program.
Translated automatically from the original word blocks. TEST VERSION: checked in a
simulator, not yet on a real robot.

Ports   A: motor,  B: motor,  E: motor,  F: motor

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import InventorHub
from pybricks.parameters import Axis, Color, Port, Side, Stop
from pybricks.pupdevices import Motor
from pybricks.tools import Matrix, StopWatch, multitask, run_task, wait
from urandom import randint

hub = InventorHub()

# Pybricks cannot play the recorded sounds of the LEGO app, so these short
# melodies replace them: (frequency, milliseconds), 0 = silence.
SOUNDS = {
    "Delivery": [(659, 120), (784, 120), (659, 120), (988, 300)],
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


def same(a, b):
    """Compare numbers as numbers and anything else as text."""
    try:
        return float(a) == float(b)
    except ValueError:
        return text(a).lower() == text(b).lower()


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


def motor_stop_type(ports, stop_type):
    for port in ports:
        motors[port].stop_type = stop_type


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


def color(port):
    """Number of the color seen by the sensor, -1 if none."""
    return sensor_values["color " + port]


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


# ---------- Program ----------

motors = {name: LegoMotor(port) for name, port in (
    ("A", Port.A), ("B", Port.B), ("E", Port.E), ("F", Port.F))}


async def display_face(number):
    if same(number, 1):
        show("9909999099000009000909990")
    if same(number, 2):
        show("9909999099000000099000990")
    if same(number, 3):
        show("9909999099000009000909990")
        await wait(100)
        show("9900099099000009000909990")
        await wait(150)
        show("9909999099000009000909990")
    if same(number, 4):
        show("9909999099000009000909990")
        await wait(100)
        show("9909999099000000099000990")
        await wait(300)
        show("9909999099000009000909990")


async def dance_move(number):
    if same(number, 1):
        for _ in range(13):
            move_start(100)
            await wait(200)
            move_start(-100)
            await wait(200)
        await motor_go_to("AE", 0)
    if same(number, 2):
        motor_stop_type("AE", Stop.HOLD)
        await motor_go_to("AE", 340)
        for _ in range(6):
            await motor_go_to("B", 20)
            await motor_go_to("B", 340)
            await motor_go_to("B", 0)
            await wait(1)
        motor_stop_type("AE", Stop.BRAKE)
        await motor_go_to("AE", 0)
    if same(number, 3):
        motor_stop_type("AE", Stop.HOLD)
        await motor_go_to("AE", 20)
        for _ in range(6):
            await motor_go_to("F", 20)
            await motor_go_to("F", 340)
            await motor_go_to("F", 0)
            await wait(1)
        motor_stop_type("AE", Stop.BRAKE)
        await motor_go_to("AE", 0)
    if same(number, 4):
        for _ in range(6):
            await motor_turn("BF", -20)
            await motor_turn("BF", 40)
            await motor_turn("BF", -20)
            await wait(1)
        await motor_go_to("BF", 0)


async def stack_1():
    center_light(0)
    hub.display.orientation(Side.RIGHT)
    move_motors("EA")
    move_speed(40)
    await motor_go_to("ABEF", 0)
    while True:
        show("9909999099000009000909990")
        await wait_until(lambda: not tapped())
        # This block waits until Lilly is tapped on the head.
        await wait_until(lambda: tapped())
        await play_sound_wait("Delivery")

        async def side_1a():
            for _ in range(3):
                await display_face(randint(1, 4))
                await wait(2000)

        async def side_1b():
            await dance_move(randint(1, 4))
            await wait(1000)

        await multitask(side_1a(), side_1b())


async def stacks():
    await stack_1()


async def main():
    # The program ends when all its stacks end. The other tasks only help.
    await multitask(
        stacks(),
        sound_task(),
        tap_task(),
        race=True)


run_task(main())
