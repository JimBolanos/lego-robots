"""
Wreckin' Bot

Pybricks version of the LEGO MINDSTORMS Robot Inventor (51515) program.
Translated automatically from the original word blocks. TEST VERSION: checked in a
simulator, not yet on a real robot.

Ports   A: motor,  B: motor,  C: distance sensor,  E: motor,  F: motor

Remote control: Xbox controller (Pybricks supports PlayStation controllers only
on the EV3). It replaces the remote control of the LEGO app.
    Left stick up / down      drive forward / backward
    Left stick left / right   turn
    A button                  hammer (motor B)
    B, X buttons              swing motor F to each side

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import InventorHub
from pybricks.iodevices import XboxController
from pybricks.parameters import Button, Color, Port, Stop
from pybricks.pupdevices import Motor, UltrasonicSensor
from pybricks.tools import StopWatch, multitask, run_task, wait

hub = InventorHub()
PORTS = {"C": Port.C}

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


def motor_power(ports, power):
    for port in ports:
        motors[port].start_power(power)


def motor_stop(ports):
    for port in ports:
        motors[port].stop()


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


async def sensors_ready():
    await wait(50)
    while None in sensor_values.values():
        await wait(5)


# ---------- Program ----------

motors = {name: LegoMotor(port) for name, port in (
    ("A", Port.A), ("B", Port.B), ("E", Port.E), ("F", Port.F))}
gamepad = connect_gamepad()


async def stack_1():
    distance_lights("C", 100, 100, 100, 100)
    motor_speed("B", 100)
    await motor_go_to("B", 0)
    while True:
        # This Code makes Wreckin’ Bot turn.
        motor_power("A", stick("left", "x") * -0.5)
        await wait(1)


async def stack_2():
    # This Code Stack makes Wreckin’ Bot move forward and backward.
    while True:
        await motor_go_to("E", 180)
        await wait_until(lambda: not stick("left", "y") == 0)
        while not (stick("left", "y") == 0):
            motor_power("E", stick("left", "y"))
            await wait(1)


async def stack_3():
    await motor_go_to("B", 270)
    motor_power("B", 100)
    await wait(300)
    motor_stop("B")


async def stack_4():
    await motor_run_time("F", 0.3, -1)
    await motor_go_to("F", 0)


async def stack_5():
    await motor_run_time("F", 0.4)
    await motor_go_to("F", 0)


async def stacks():
    await sensors_ready()
    await multitask(
        stack_1(),
        stack_2(),
        when(lambda: pad_button(Button.A), stack_3),
        when(lambda: pad_button(Button.B), stack_4),
        when(lambda: pad_button(Button.X), stack_5))


async def main():
    # The program ends when all its stacks end. The other tasks only help.
    await multitask(
        stacks(),
        distance_task("C"),
        race=True)


run_task(main())
