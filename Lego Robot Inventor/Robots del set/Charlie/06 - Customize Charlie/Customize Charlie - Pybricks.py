"""
Charlie - Customize Charlie

Pybricks version of the LEGO MINDSTORMS Robot Inventor (51515) program.
Translated automatically from the original word blocks. TEST VERSION: checked in a
simulator, not yet on a real robot.

Ports   A: motor,  B: motor,  E: motor,  F: motor

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import InventorHub
from pybricks.parameters import Color, Port, Side, Stop
from pybricks.pupdevices import Motor
from pybricks.tools import Matrix, StopWatch, multitask, run_task, wait

hub = InventorHub()

HAPPY = [
    "7707700000980988908900000",
    "7707700000890899809800000",
]

SILLY = [
    "0707770000000999909999000",
    "7707000007990009909900099",
]

SCARED = [
    "0000000000990999909900000",
    "0000099900999009990900000",
    "0000099900999009990900000",
    "0000000000990999909900000",
    "0000000999009999099900000",
    "0000000999009999099900000",
]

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

# Pybricks cannot play the recorded sounds of the LEGO app, so these short
# melodies replace them: (frequency, milliseconds), 0 = silence.
SOUNDS = {
    "Hello": [(523, 150), (784, 250)],
    "Humming": [(392, 250), (440, 250), (494, 250), (440, 250), (392, 400)],
    "Scared": [(900, 60), (1000, 60), (900, 60), (1000, 60), (900, 60), (1000, 60), (1200,
        200)],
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


async def motor_turn(ports, degrees, speed=None):
    await multitask(*[
        motors[p].turn(degrees, motors[p].speed if speed is None else speed)
        for p in ports])


async def motor_run_time(ports, time, direction=1, speed=None):
    await multitask(*[
        motors[p].run_time(time, direction * (motors[p].speed if speed is None else speed))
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


async def motor_go_to_relative(ports, position, speed):
    await multitask(*[
        motors[p].turn(position - motor_position(p), abs(speed)) for p in ports])


move_ports = "AB"
move_default_speed = 50


def move_motors(ports):
    """Choose the left and right motor."""
    global move_ports
    move_ports = ports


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


def color(port):
    """Number of the color seen by the sensor, -1 if none."""
    return sensor_values["color " + port]


timer_clock = StopWatch()


def timer():
    return timer_clock.time() / 1000


def reset_timer():
    timer_clock.reset()


async def calibrate_charlie():
    """Moves both arms to their home position."""
    reset_timer()
    motor_start("B", 1, 70)
    motor_start("F", 1, -70)
    await wait_until(lambda: (motor_actual_speed("B") < 15 and timer() > 0.25) or timer() > 1)
    motor_stop("B")
    await wait_until(lambda: (motor_actual_speed("F") > -15 and timer() > 0.25) or timer() > 1)
    motor_stop("F")
    await wait(200)
    motor_set_position("B", motor_absolute("B"))
    motor_set_position("F", motor_absolute("F") - 360)
    await motor_go_to_relative("BF", 0, 30)


# ---------- Program ----------

motors = {name: LegoMotor(port) for name, port in (
    ("A", Port.A), ("B", Port.B), ("E", Port.E), ("F", Port.F))}


async def charlie_happy():
    animate(HAPPY, 8, True)
    play_sound("Hello")
    await move(10, "cm")
    await motor_turn("F", 90)
    for _ in range(3):
        await motor_run_time("F", 0.2, -1)
        await motor_run_time("F", 0.2)
        await wait(1)
    await motor_go_to("F", 0)


async def charlie_silly():
    animate(SILLY, 2, True)
    play_sound("Humming")
    await move(10, "cm", 100)
    for _ in range(2):
        await motor_go_to("B", 90, "clockwise")
        await motor_go_to("B", 270, "counterclockwise")
        await wait(1)
    await motor_go_to("B", 0)


async def charlie_scared():
    animate(SCARED, 8, True)
    play_sound("Scared")
    await motor_turn("BF", 90)
    await move(5, "cm", -100)
    await motor_turn("BF", -90)


async def stack_1():
    center_light(0)
    hub.display.orientation(Side.LEFT)
    animate(BLINKING, 8, True)
    await calibrate_charlie()
    move_motors("AE")
    motor_speed("F", -75)
    await motor_turn("BF", 90)
    await motor_turn("BF", -90)
    # Here, the "Charlie Happy" My Block is called.
    await charlie_happy()
    animate(BLINKING, 8, True)
    await wait(2000)
    await charlie_silly()
    animate(BLINKING, 8, True)
    await wait(2000)
    await charlie_scared()
    animate(BLINKING, 8, True)


async def stacks():
    await stack_1()


async def main():
    # The program ends when all its stacks end. The other tasks only help.
    await multitask(
        stacks(),
        display_task(),
        sound_task(),
        race=True)


run_task(main())
