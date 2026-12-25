"""
Print and Scan

Pybricks version of the LEGO MINDSTORMS Robot Inventor (51515) program.
Translated automatically from the original word blocks. TEST VERSION: checked in a
simulator, not yet on a real robot.

Ports   A: motor,  B: motor,  C: motor,  D: color sensor,  E: distance sensor

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import InventorHub
from pybricks.parameters import Button, Color, Port, Stop
from pybricks.pupdevices import ColorSensor, Motor, UltrasonicSensor
from pybricks.tools import Matrix, StopWatch, multitask, run_task, wait
from umath import floor

hub = InventorHub()
PORTS = {"D": Port.D, "E": Port.E}

CHOOSE = [
    "9000090000900000000066099",
    "8900089000890000000066088",
    "7890078900789000000066099",
    "6789067890678900000066088",
    "5678956789567890000066099",
    "4569245692456920000066088",
    "3492134921349910000066099",
    "2991029910299900000066088",
    "9190091900919900000066099",
    "1090010900109900000066088",
    "0000000000900000000099066",
    "0000000000159000000088066",
    "0000000000009990000099066",
    "0000090000009900000088066",
    "0000015900009900000099066",
    "0000000959009900000088066",
    "9000000900009900000099066",
    "1590000900009900000088066",
    "0095900900009900000099066",
    "0090000900009900000088066",
]

CELEBRATE = [
    "0000000000000000000000900",
    "0000000000000000090000800",
    "0000000000009000080000700",
    "0000000000009000050000300",
    "0000000000009000010000100",
    "0000000600069600060000100",
    "0000005750079700575000100",
    "0000007970099900797000100",
    "7080708980898980898070807",
    "9080909890986890898090909",
    "9080909690965690868090909",
    "7090709190919190919070907",
    "0707070907090907090707070",
    "7090709090909090909070907",
    "6080608080808080808060806",
    "4070407070707070707040704",
    "3060306060606060606030603",
    "5050505050505050505050505",
    "0000000000000000000000000",
]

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


def round_half_up(value):
    return int(floor(value + 0.5))


def divide(a, b):
    return a / b if b else 0


def letter(index, value):
    value = text(value)
    index = int(index)
    return value[index - 1] if 1 <= index <= len(value) else ""


def item(index, items):
    index = int(index)
    return items[index - 1] if 1 <= index <= len(items) else ""


def item_number(value, items):
    for i, other in enumerate(items):
        if same(value, other):
            return i + 1
    return 0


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


def motor_start(ports, direction=1, speed=None):
    for port in ports:
        m = motors[port]
        m.start(direction * (m.speed if speed is None else speed))


def motor_stop(ports):
    for port in ports:
        motors[port].stop()


def motor_acceleration(ports, acceleration):
    for port in ports:
        if motors[port].motor:
            motors[port].motor.stop()
            motors[port].motor.control.limits(acceleration=acceleration)


def motor_set_position(ports, position=0):
    for port in ports:
        motors[port].zero = motors[port].angle() - position


def motor_position(port):
    """Relative position in degrees."""
    return motors[port].angle() - motors[port].zero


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


async def animate_wait(frames, fps, loop):
    animate(frames, fps, False)
    job = animation_job
    while animation_busy and job == animation_job:
        await wait(5)


def show(digits):
    """Show a picture: 25 digits, 0 = off and 9 = brightest."""
    global animation_job, animation
    animation_job += 1
    animation = None
    hub.display.icon(picture(digits))


async def show_for(digits, time):
    show(digits)
    await seconds(time)
    display_off()


def display_off():
    global animation_job, animation
    animation_job += 1
    animation = None
    hub.display.off()


def set_brightness(value):
    global brightness
    brightness = clamp(value, 0, 100)


def set_pixel(x, y, value):
    x, y = round(x), round(y)
    if 1 <= x <= 5 and 1 <= y <= 5:
        hub.display.pixel(y - 1, x - 1, round(clamp(value, 0, 100)))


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


def reflection(port):
    return sensor_values["reflection " + port]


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


def button(name):
    return name in hub.buttons.pressed()


async def sensors_ready():
    await wait(50)
    while None in sensor_values.values():
        await wait(5)


# ---------- Program ----------

motors = {name: LegoMotor(port) for name, port in (
    ("A", Port.A), ("B", Port.B), ("C", Port.C))}

text_ = 0
pixel = 0
width = 0
height = 0
dot_mode = 0
resolution = 0
scan = 0
contrast = 0
char = 0
image = 0
x = 0
matrix = 0
image_hex = 0
column = 0
row = 0
i = 0
hex = []
bin = []
char_ = []
print_font = []
matrix_font = []


async def calibrate():
    global dot_mode, resolution
    resolution = 7
    dot_mode = 0
    motor_acceleration("AC", 800)
    motor_speed("B", 75)
    await motor_go_to("B", 35)
    motor_start("C", 1, 20)
    for _ in range(10):
        await wait_until(lambda: distance("E") > 100)
    motor_stop("C")
    motor_set_position("C", -700)
    await run_to_pixel(0)


async def print_text(text__):
    global char, image, image_hex, matrix, x
    char = 1
    for _ in range(round(len(text(text__)))):
        matrix = item(item_number(letter(char, text__), char_), matrix_font)
        image_hex = item(item_number(letter(char, text__), char_), print_font)
        set_brightness(100)
        await show_for(text(matrix), 2)
        image = text(letter(1, image_hex)) + text(letter(2, image_hex)) + text(letter(3, image_hex))
        image = text(image) + text(letter(4, image_hex)) + text(letter(5, image_hex)) + text(letter(6, image_hex))
        image = text(image) + text(round_half_up(num(item(item_number(letter(7, image_hex), hex), bin))))
        x = 0
        for _ in range(round(len(text(image_hex)) - 7)):
            image = text(image) + text(item(item_number(letter(x + 8, image_hex), hex), bin))
            x += 1
            await wait(1)
        await print_image(image)
        char += 1
        await wait(1)


async def print_image(image_):
    global column, height, pixel, row, width
    motor_set_position("A", 0)
    width = round_half_up(num(text(letter(1, image_)) + text(letter(2, image_)) + text(letter(3, image_))))
    height = round_half_up(num(text(letter(4, image_)) + text(letter(5, image_)) + text(letter(6, image_))))
    pixel = 0
    column = 0
    for _ in range(round(height)):
        row = 0
        for _ in range(round(width)):
            if same(letter(pixel + 7, image_), 0):
                await run_to_pixel(row + 7)
                await motor_go_to("B", 348)
                await wait(100)
                if same(letter(pixel + 8, image_), 1) or dot_mode == 1:
                    await motor_go_to("B", 35)
                set_brightness(50 * (divide(pixel, width * height) + 1))
                show(text(matrix))
            pixel += 1
            row += 1
            await wait(1)
        column += 1
        await run_to_line(column)
        await wait(1)


async def scan_image():
    global column, height, image, matrix, pixel, row, width
    display_off()
    await run_to_pixel(0)
    motor_set_position("A", 0)
    width = 35
    height = 35
    image = text(0) + text(width) + text(0) + text(height)
    pixel = 0
    column = 0
    for _ in range(round(height)):
        row = 0
        for _ in range(round(width)):
            await run_to_pixel(row)
            if reflection("D") < contrast:
                set_pixel(round_half_up(0.5 + divide(column, height / 5)), round_half_up(5.5 - divide(row, width / 5)), 55 + (contrast - reflection("D")) * 3)
                image = text(image) + text(0)
            else:
                image = text(image) + text(1)
            pixel += 1
            row += 1
            await wait(1)
        column += 1
        await run_to_line(column)
        await wait(1)
    matrix = "9876587654765436543254321"


async def run_to_pixel(pixel_):
    global x
    x = divide(num(pixel_), resolution) - 7.5
    x = -0.0225 * ((x * x) * (x * x)) + 0.405 * (x * (x * x)) - (1.42 * (x * x)) + 69.7 * x - 679.7
    await motor_go_to_relative("C", x, 60)


async def run_to_line(line):
    await motor_go_to("B", 35)
    await motor_go_to_relative("C", -1600, 100)
    await motor_go_to_relative("A", 73.43 * divide(num(line), resolution), 80)


async def initialize_lists():
    global i
    bin.clear()
    bin.append("0000")
    bin.append("0001")
    bin.append("0010")
    bin.append("0011")
    bin.append("0100")
    bin.append("0101")
    bin.append("0110")
    bin.append("0111")
    bin.append(1000)
    bin.append(1001)
    bin.append(1010)
    bin.append(1011)
    bin.append(1100)
    bin.append(1101)
    bin.append(1110)
    bin.append(1111)
    char_.clear()
    i = 1
    for _ in range(26):
        char_.append(letter(i, "ABCDEFGHIJKLMNOPQRSTUVWXYZ"))
        i += 1
        await wait(1)
    hex.clear()
    i = 1
    for _ in range(16):
        hex.append(letter(i, "0123456789abcdef"))
        i += 1
        await wait(1)
    matrix_font.clear()
    matrix_font.append("0990090090999909009090090")
    matrix_font.append("9990090090999009009099900")
    matrix_font.append("0999090000900009000009990")
    matrix_font.append("9990090090900909009099900")
    matrix_font.append("9999090000999009000099990")
    matrix_font.append("9999090000999009000090000")
    matrix_font.append("0999090000900999000909990")
    matrix_font.append("9009090090999909009090090")
    matrix_font.append("9990009000090000900099900")
    matrix_font.append("9999900090000909009009900")
    matrix_font.append("9009090900990009090090090")
    matrix_font.append("9000090000900009000099990")
    matrix_font.append("9000999099909099000990009")
    matrix_font.append("9000999009909099009990009")
    matrix_font.append("0990090090900909009009900")
    matrix_font.append("9990090090999009000090000")
    matrix_font.append("0990090090900900990000990")
    matrix_font.append("9990090090999009009090009")
    matrix_font.append("0999090000099000009099900")
    matrix_font.append("9999900900009000090000900")
    matrix_font.append("9009090090900909009009900")
    matrix_font.append("9000990009900090909000900")
    matrix_font.append("9000990009909099909990009")
    matrix_font.append("9009090090099009009090090")
    matrix_font.append("9000909090009000090000900")
    matrix_font.append("9999000900090009000099990")
    print_font.clear()
    print_font.append("0250251ffffffffffffffffffffffffff9fffffc1ffffe03ffffc03ffff803fffe007fff3807ff9f83ffcfe1ffe780fff201fff803fff00fffe01fffe07ffff0fffffbfffffffffffffffffffffffffffff")
    print_font.append("0250251ffffffffffffffffffffffffffffffffffffffe00007f00003f80001fcfcfcfe7e7e7f3f3f3f9f9f9fcfcfcfe3c3c7f1e0c3f86003fe0103ff81e3fff3ffffffffffffffffffffffffffffffffff")
    print_font.append("0250251fffffffffffffffffffffffffffe03fff8007ff8001ff83f07fc7fe3fc7ff8fe3ffc7f3fff3f9fff9fcfffcfe3ffc7f1ffe3fc7fe3fe0fc1ff83e1fff3fbffffffffffffffffffffffffffffffff")
    print_font.append("0250251ffffffffffffffffffffffffffffffffc0000fe00007f00003f9fff9fcfffcfe7ffe7f3fff3f9fff9fc7ff8fe3ffc7f0ffc3fc1f83ff0003ffc003fff807ffffffffffffffffffffffffffffffff")
    print_font.append("0250251ffffffffffffffffffffffffffffffffffffffe00007f00003f80001fcfcfcfe7e7e7f3f3f3f9f9f9fcfcfcfe7e7e7f3f3f3f9f9f9fcfcfcfe7e7e7f3fffffffffffffffffffffffffffffffffff")
    print_font.append("0250251fffffffffffffffffffffffffffffffffffffffffffff00003f80001fc0000fffe7e7fff3f3fff9f9fffcfcfffe7e7fff3f3fff9f9fffcfcfffffe7fffffffffffffffffffffffffffffffffffff")
    print_font.append("0250251fffffffffffffffffffffffffffe07fffc00fff8001ffc3f07fc7fe3fc3ff8fe3ffc7f1fff3f9fff9fcf9fcfe3cfe7f1e7e3f8f3f1fc79f1ff00e0ff8070ffe03dffffffffffffffffffffffffff")
    print_font.append("0250251ffffffffffffffffffffffffffffffffc0000fe00007f00003fff9fffffcfffffe7fffff3fffff9fffffcfffffe7fffff3fff80001fc0000fe00007fffffffffffffffffffffffffffffffffffff")
    print_font.append("0250251ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff00003f80001fc0000fffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff")
    print_font.append("0250251fffffffffffffffffffffffffffffffffffffffefffff83ffffc1ffffc3ffffe3fffff3fffff8fffffc7ffffe00007f80003ff0001ffffffffffffffffffffffffffffffffffffffffffffffffff")
    print_font.append("0250251ffffffffffffffffffffffffffffffffffffffe00007f00003f80001fff87ffffe1fffff07ffff01fffe087ffe0e1ffc1f87fc1fe1fc1ff8fe3ffe7f3fffbfbfffffffffffffffffffffffffffff")
    print_font.append("0250251fffffffffffffffffffffffffffffffffffffffffffff00003f80001fc0000fe7fffff3fffff9fffffcfffffe7fffff3fffff9fffffcffffffffffffffffffffffffffffffffffffffffffffffff")
    print_font.append("0250251ffffffffffffffffffffffffff80001fc0000fffff07fffc03fff007ffc01fff807fff01ffff87ffffc0fffff80fffff80fffff80fffff80fe00007f00003f80001fffffffffffffffffffffffff")
    print_font.append("0250251ffffffffffffffffffffffffffffffffc0000fe00007ffff83ffff83ffff07ffff07fffe0ffffe0ffffc1ffffc1ffff83ffff80001fc0000fe00007fffffffffffffffffffffffffffffffffffff")
    print_font.append("0250251fffffffffffffffffffffffffffc03fffc007ff8001ff83f07fc7fe3fc7ff8fe3ffc7f3fff3f9fff9fcfffcfe3ffc7f1ffe3f87fe1fe1fe1ff8181ffe001fff801ffff87ffffffffffffffffffff")
    print_font.append("0250251ffffffffffffffffffffffffffffffffffffffe00007f00003f80001fff9fcfffcfe7ffe7f3fff3f9fff9fcfffc7e7ffe3e3fff0e1fffc01ffff01ffffc1ffffffffffffffffffffffffffffffff")
    print_font.append("0250251fffffffffffffffffffffffffffc03fff8007ff8001ff87f87fc7fe3fc7ff8fe3ffc7f3fff3f9fff9fc9ffcfe0ffc7f07fe3fc7fe3fc1fe1fe0001fe2001ff3c03ffdfffffffffffffffffffffff")
    print_font.append("0250251ffffffffffffffffffffffffffffffffc0000fe00007f00003fff9f9fffcfcfffe7e7fff3f3fff1f9fff0fcfff03e7fe01e3fc0c01fc0e01fe1f81ff3ff3ffbfffffffffffffffffffffffffffff")
    print_font.append("0250251fffffffffffffffffffffffffffffffff8fffff87c1ff83c07fc7c21fc7e38fe3e3c7f3f1f3f9f8f9fcfc7cfe3c7c7f1e3c3fc61c3fe01c3ff81f3fff3ffffffffffffffffffffffffffffffffff")
    print_font.append("0250251ffffffffffffffffffffffffffffffffffffcfffffe7fffff3fffff9fffffcfffffe7f00003f80001fc0000fffffe7fffff3fffff9fffffcfffffe7fffff3fffffffffffffffffffffffffffffff")
    print_font.append("0250251fffffffffffffffffffffffffffffffff8000ff80007f80003f87ffffc7ffffe3fffff3fffff9fffffc7ffffe3fffff0fffffc0001ff0000ffc0007fffffffffffffffffffffffffffffffffffff")
    print_font.append("0250251ffffffffffffffffffffffffffffff9fffff0ffffc07fff007ffe01fff807fff01ffff07ffff87ffffc0fffff80fffff00fffff00fffff01ffffe07ffffe3fffffdfffffffffffffffffffffffff")
    print_font.append("0250251fffff9ffffc0ffff007ff800ffc007ffc07fffe0fffff007ffff007ffff003ffff807ffff83ffff81fffc00fff003ff801fff80ffffc1ffffe00ffffe007ffff003ffff00fffff87ffffffffffff")
    print_font.append("0250251ffffffffffffffffffffffffffbfffffcfffefe1ffc7f07fc3fe1f83ff8383ffe083fffc07ffff07fffe01fffe083ffe1e0ffc1fc3fc1ff0fe3ffc7f3fffbfffffffffffffffffffffffffffffff")
    print_font.append("0250251ffffffffffffffffffffffffffffffdfffff8fffff87ffff03ffff07fffe07fffe0fff001fff801fffc003fffff07ffffc1fffff83ffffe0fffffc7fffff3fffffffffffffffffffffffffffffff")
    print_font.append("0250251ffffffffffffffffffffffffffffffffc7ffffe1ffe7f07ff3f81ff9fc83fcfe60fe7f3c3f3f9f0f9fcfc1cfe7f067f3fe13f9ff81fcffe0fe7ff87f3fff3fffffffffffffffffffffffffffffff")


async def stack_1():
    global contrast, text_
    await initialize_lists()
    await calibrate()
    set_brightness(100)
    animate(CHOOSE, 4, True)
    await wait_until(lambda: button(Button.LEFT) or button(Button.RIGHT))
    if button(Button.LEFT):
        # Enter the text that will be printed here.
        text_ = "LEGO"
        await write(text_)
        await print_text(text_)
        await animate_wait(CELEBRATE, 8, False)
    else:
        # In scan mode, anything less than this threshold will be scanned as a dark spot.
        contrast = 95
        while True:
            if button(Button.RIGHT):
                await scan_image()
            else:
                await print_image(image)
            await animate_wait(CELEBRATE, 8, False)
            animate(CHOOSE, 4, True)
            await wait_until(lambda: button(Button.LEFT) or button(Button.RIGHT))


async def stacks():
    await sensors_ready()
    await stack_1()


async def main():
    # The program ends when all its stacks end. The other tasks only help.
    await multitask(
        stacks(),
        color_task("D", False, True),
        distance_task("E"),
        display_task(),
        race=True)


run_task(main())
