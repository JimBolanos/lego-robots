"""
Charlie - Drum solo

Pybricks version of the LEGO MINDSTORMS Robot Inventor (51515) program.
Translated automatically from the original word blocks. TEST VERSION: checked in a
simulator, not yet on a real robot.

Ports   B: motor,  F: motor

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import InventorHub
from pybricks.parameters import Color, Port, Side, Stop
from pybricks.pupdevices import Motor
from pybricks.tools import Matrix, StopWatch, multitask, run_task, wait

hub = InventorHub()

COOL = [
    "0000077077999999909900000",
    "7700000077999999909900000",
    "0000077077999999909900000",
    "7700000077999999909900000",
    "0000077077000009999999099",
    "0007777000999999909900000",
    "0000077077000009999999099",
    "0007777000999999909900000",
]

COOL_FAST = [
    "0000077077999999909900000",
    "7700000077999999909900000",
    "0000077077999999909900000",
    "7700000077999999909900000",
    "0000077077000009999999099",
    "0007777000999999909900000",
    "0000077077000009999999099",
    "0007777000999999909900000",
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
    "1234": [(880, 120), (0, 380), (880, 120), (0, 380), (880, 120), (0, 380), (880, 120), (0,
        380)],
    "Yes": [(660, 100), (990, 200)],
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


async def charlie_drums(bars, tempo):
    """Plays the drums with both arms."""
    bars = round(clamp(bars, 1, 64))
    tempo = clamp(tempo, 30, 400)
    delay = round(15000 / tempo)
    factor = clamp(tempo / 110, 0.7, 1.4)
    b_down = -50 * factor
    b_up = b_down * -0.9
    f_down = 55 * factor
    f_up = f_down * -0.7
    for bar in range(bars):
        last = f_down if bar == bars - 1 else None
        for b, f in ((b_down * 1.2, f_up), (b_up, 0), (b_down, None), (b_up, None),
                     (b_down, f_down * 1.2), (b_up, f_up), (b_down, 0), (b_up, last)):
            motor_power("B", b)
            if f == 0:
                motor_stop("F")
            elif f is not None:
                motor_power("F", f)
            await wait(delay)
    motor_stop("BF")


# ---------- Program ----------

motors = {name: LegoMotor(port) for name, port in (
    ("B", Port.B), ("F", Port.F))}


async def stack_1():
    center_light(0)
    hub.display.orientation(Side.LEFT)
    show("7707700000999999909900000")
    await calibrate_charlie()
    await motor_go_to("B", 15)
    await motor_go_to("F", 345)
    await play_sound_wait("1234")
    animate(COOL, 5, True)
    # You can change these values to alter the drumming tempo and length.
    await charlie_drums(4, 80)
    animate(COOL_FAST, 8, True)
    await charlie_drums(4, 130)
    await motor_go_to("B", 15)
    await motor_go_to("F", 345)
    # This loop contains the drum solo at the end.
    for _ in range(8):
        await wait(100)
        motor_power("BF", 50)
        await wait(100)
        motor_power("BF", -50)
    play_sound("Yes")
    animate(BLINKING, 8, True)
    await motor_go_to("BF", 0)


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
