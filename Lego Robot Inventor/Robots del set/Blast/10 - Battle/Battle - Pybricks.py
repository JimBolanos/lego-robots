"""
Blast - Battle

Pybricks version of the LEGO MINDSTORMS Robot Inventor (51515) program.
Translated automatically from the original word blocks. TEST VERSION: checked in a
simulator, not yet on a real robot.

Ports   A: motor,  B: motor,  C: motor,  D: motor

Remote control: Xbox controller (Pybricks supports PlayStation controllers only
on the EV3). It replaces the remote control of the LEGO app.
    Left stick              drive
    Right stick up / down   move the arms and the head
    A button                action of the extension (for example, the claw)

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import InventorHub
from pybricks.iodevices import XboxController
from pybricks.parameters import Axis, Button, Color, Port, Side, Stop
from pybricks.pupdevices import Motor
from pybricks.tools import Matrix, StopWatch, multitask, run_task, wait
from umath import sqrt

hub = InventorHub()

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

# Pybricks cannot play the recorded sounds of the LEGO app, so these short
# melodies replace them: (frequency, milliseconds), 0 = silence.
SOUNDS = {
    "Whirl": [(400, 50), (500, 50), (600, 50), (700, 50), (800, 50), (700, 50), (600, 50), (500,
        50), (400, 80)],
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


async def blast_toggle_action():
    """Opens or closes the claw."""
    reset_timer()
    if motor_position("B") < 500:
        motor_power("B", 100)
        await wait(200)
        await wait_until(lambda: motor_actual_speed("B") < 10 or timer() > 0.8)
        motor_stop("B")
        motor_set_position("B", 1000)
    else:
        motor_power("B", -100)
        await wait(200)
        await wait_until(lambda: motor_actual_speed("B") > -10 or timer() > 0.8)
        motor_stop("B")
        await motor_turn("B", 55)
        motor_set_position("B", 0)


def remote_control(ports, x, y):
    """Drives with a joystick."""
    move_motors(ports)
    if abs(x) < 10 and abs(y) < 10:
        move_stop()
    elif -35 <= y <= 35:
        move_start(x, abs(x) * 0.7)
    else:
        move_start(x * 0.8, y)


# ---------- Program ----------

motors = {name: LegoMotor(port) for name, port in (
    ("A", Port.A), ("B", Port.B), ("C", Port.C), ("D", Port.D))}
gamepad = connect_gamepad()


async def stack_1():
    center_light(9)
    hub.display.orientation(Side.RIGHT)
    animate(SCANNING, 5, True)
    await calibrate_blast()
    move_motors("CA")
    while True:
        remote_control("CA", stick("left", "x"), stick("left", "y"))
        motor_power("D", stick("right", "y") * -1)
        await wait(1)


async def stack_2():
    play_sound("Whirl")
    # Blast will perform different actions depending on the attached extension.
    await blast_toggle_action()


async def stacks():
    await multitask(
        stack_1(),
        when(lambda: pad_button(Button.A), stack_2))


async def main():
    # The program ends when all its stacks end. The other tasks only help.
    await multitask(
        stacks(),
        display_task(),
        sound_task(),
        yaw_task(),
        race=True)


run_task(main())
