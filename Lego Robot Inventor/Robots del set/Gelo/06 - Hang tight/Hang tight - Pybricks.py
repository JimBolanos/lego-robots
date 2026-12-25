"""
Gelo - Hang tight

Pybricks version of the LEGO MINDSTORMS Robot Inventor (51515) program.
Translated automatically from the original word blocks. TEST VERSION: checked in a
simulator, not yet on a real robot.

Ports   A: motor,  B: motor,  C: motor,  D: motor,  E: distance sensor

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import InventorHub
from pybricks.parameters import Port, Side, Stop
from pybricks.pupdevices import Motor, UltrasonicSensor
from pybricks.tools import StopWatch, multitask, run_task, wait

hub = InventorHub()
PORTS = {"E": Port.E}

# Pybricks cannot play the recorded sounds of the LEGO app, so these short
# melodies replace them: (frequency, milliseconds), 0 = silence.
SOUNDS = {
    "Initialize": [(330, 120), (440, 120), (554, 120), (659, 240)],
    "Activate": [(440, 100), (660, 100), (880, 200)],
    "Kick": [(250, 40), (150, 100)],
    "Deactivate": [(880, 100), (660, 100), (440, 200)],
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


def move_start_tank_power(left, right):
    motors[move_ports[0]].start_power(-left)
    motors[move_ports[1]].start_power(right)


def move_stop():
    for port in move_ports:
        motors[port].stop()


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


def distance_lights(port, *lights):
    """Four lights around the eyes, 0 to 100 each."""
    sensor_lights[port] = [round(clamp(num(light), 0, 100)) for light in lights]


timer_clock = StopWatch()


def timer():
    return timer_clock.time() / 1000


def reset_timer():
    timer_clock.reset()


def side_up(side):
    return hub.imu.up() == side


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


def gelo_stop():
    for ports in ("AB", "CD"):
        move_motors(ports)
        move_stop()


# ---------- Program ----------

motors = {name: LegoMotor(port) for name, port in (
    ("A", Port.A), ("B", Port.B), ("C", Port.C), ("D", Port.D))}


async def stack_1():
    distance_lights("E", 100, 100, 100, 100)
    await play_sound_wait("Initialize")
    await gelo_legs("trick")
    await motor_go_to("D", 0, "counterclockwise")
    reset_timer()
    play_sound("Activate")
    move_motors("CD")
    move_start_tank_power(50, 50)
    move_motors("AB")
    move_start_tank_power(-50, 50)
    # After some time, Gelo shifts gears.
    await wait(10000)
    play_sound("Kick")
    move_motors("CD")
    move_start_tank_power(70, 60)
    move_motors("AB")
    move_start_tank_power(-60, 70)
    await wait(10000)
    play_sound("Kick")
    move_motors("CD")
    move_start_tank_power(80, 80)
    move_motors("AB")
    move_start_tank_power(-80, 80)


async def stack_2():
    # This Code Stack controls the duration of the game.
    await stop_other_stacks(stack_2)
    gelo_stop()
    play_sound("Deactivate")
    motor_speed("ABCD", 15)
    await motor_go_to("ABCD", 180)
    distance_lights("E", 0, 0, 0, 0)
    await wait(2000)
    raise SystemExit


async def stack_3():
    # This Code Stack stops the program if Gelo flips over.
    await play_sound_wait("Deactivate")
    raise SystemExit


async def stacks():
    await sensors_ready()
    await multitask(
        stoppable(stack_1),
        when(lambda: timer() > 30, stack_2),
        when(lambda: side_up(Side.FRONT), stack_3))


async def main():
    # The program ends when all its stacks end. The other tasks only help.
    await multitask(
        stacks(),
        distance_task("E"),
        sound_task(),
        race=True)


run_task(main())
