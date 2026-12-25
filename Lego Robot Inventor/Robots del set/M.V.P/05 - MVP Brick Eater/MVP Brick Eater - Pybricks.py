"""
M.V.P. - MVP Brick Eater

Pybricks version of the LEGO MINDSTORMS Robot Inventor (51515) program.
Translated automatically from the original word blocks. TEST VERSION: checked in a
simulator, not yet on a real robot.

Ports   A: motor,  B: motor,  D: motor

Remote control: Xbox controller (Pybricks supports PlayStation controllers only
on the EV3). It replaces the remote control of the LEGO app.
    Left stick up / down       drive forward / backward
    Right stick left / right   steer
    MENU button                spit out bricks when reversing: on / off

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import InventorHub
from pybricks.iodevices import XboxController
from pybricks.parameters import Button, Color, Port, Stop
from pybricks.pupdevices import Motor
from pybricks.tools import Matrix, StopWatch, multitask, run_task, wait
from umath import floor

hub = InventorHub()

BRICK_EATING = [
    "9078980000700070000898709",
    "8907870009000009000787098",
    "7890700008900098000070987",
    "0789090007800087000909870",
]

BRICK_SPITTING = [
    "9870900008700078000090789",
    "8709890007000007000989078",
    "7098780000900090000878907",
    "0987070009800089000707890",
]

WAITING = [
    "5555555555555555555555555",
    "9999999999999999999999999",
]

# Pybricks cannot play the recorded sounds of the LEGO app, so these short
# melodies replace them: (frequency, milliseconds), 0 = silence.
SOUNDS = {
    "Brick Eating": [(300, 60), (200, 60), (0, 50), (300, 60), (200, 60), (0, 50), (300, 60),
        (200, 60), (0, 50), (150, 150)],
    "Reverse": [(1000, 300), (0, 200), (1000, 300), (0, 200), (1000, 300)],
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


def round_half_up(value):
    return int(floor(value + 0.5))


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


def motor_absolute(port):
    """Absolute position, 0 to 359 degrees."""
    return motors[port].angle() % 360


def motor_actual_speed(port):
    """Measured speed in %."""
    m = motors[port].motor
    return round(m.speed() * 100 / SPEED_100) if m else 0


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


timer_clock = StopWatch()


def timer():
    return timer_clock.time() / 1000


def reset_timer():
    timer_clock.reset()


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


def slider_event(value, event):
    return {"high": value > 12, "low": value < -12, "released": value == 0}[event]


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


async def calibrate_mvp():
    """Centers the steering."""
    reset_timer()
    motor_start("A", 1, 80)
    await wait_until(lambda: (motor_actual_speed("A") < 10 and timer() > 0.5) or timer() > 2)
    motor_stop("A")
    await wait(200)
    position = motor_absolute("A")
    motor_set_position("A", position - (15 + round_half_up((position - 90) / 30) * 30))
    await motor_go_to_relative("A", 0, 35)


async def mvp_remote_control(x, y):
    """Drives with motor B and steers with motor A."""
    move_motors("BA")
    x, y = clamp(x, -100, 100), clamp(y, -100, 100)
    drive = 0 if -12 <= y <= 12 else y * 1.25
    if x == 0:
        motor_power("B", -drive)
        if abs(motor_position("A")) > 10:
            await motor_go_to_relative("A", 0, 100)
    else:
        turn = x * -0.65 - motor_position("A")
        if -5 <= turn <= 5:
            turn = 0
        elif -30 <= turn <= 30:
            turn = turn * (1.3 - abs(turn) / 67)
        else:
            turn = turn * 0.85
        move_start_tank_power(drive, turn)


# ---------- Program ----------

motors = {name: LegoMotor(port) for name, port in (
    ("A", Port.A), ("B", Port.B), ("D", Port.D))}
gamepad = connect_gamepad()


async def stack_1():
    await calibrate_mvp()
    while True:
        await mvp_remote_control(stick("right", "x") * -1, stick("left", "y") * -1)
        await wait(1)


async def stack_2():
    # This Code Stack controls the Brick Eater when driving forward.
    motor_power("D", -100)
    animate(BRICK_EATING, 6, True)
    play_sound("Brick Eating")


async def stack_3():
    play_sound("Reverse")
    # If the switch is on, spit out bricks when driving backward, else close the tray.
    if switch_on:
        motor_power("D", 100)
        animate(BRICK_SPITTING, 6, True)
    else:
        # If the tray doesn't close, try changing this value to 80, 170, 260, or 350.
        await motor_go_to("D", 260, "counterclockwise")
        display_off()


async def stack_4():
    motor_stop("D")
    animate(WAITING, 1, True)


async def stacks():
    await multitask(
        stack_1(),
        when(lambda: slider_event(stick("left", "y"), "high"), stack_2),
        when(lambda: slider_event(stick("left", "y"), "low"), stack_3),
        when(lambda: slider_event(stick("left", "y"), "released"), stack_4, True))


async def main():
    # The program ends when all its stacks end. The other tasks only help.
    await multitask(
        stacks(),
        display_task(),
        sound_task(),
        switch_task(),
        race=True)


run_task(main())
