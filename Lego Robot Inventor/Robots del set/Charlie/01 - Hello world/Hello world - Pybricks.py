"""
Charlie - Hello world

Pybricks version of the LEGO MINDSTORMS Robot Inventor (51515) program.
Translated automatically from the original word blocks. TEST VERSION: checked in a
simulator, not yet on a real robot.

To use it: open https://code.pybricks.com, import this file and run it.
"""

from pybricks.hubs import InventorHub
from pybricks.parameters import Color, Side
from pybricks.tools import Matrix, StopWatch, multitask, run_task, wait

hub = InventorHub()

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
}

# ---------- Helpers that work like the LEGO blocks ----------


def text(value):
    """Convert a value to text the way word blocks do."""
    if isinstance(value, float) and value == int(value):
        value = int(value)
    return str(value)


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


# ---------- Program ----------


async def stack_1():
    center_light(0)
    hub.display.orientation(Side.LEFT)
    # You can choose other animations here.
    animate(BLINKING, 8, True)
    await play_sound_wait("Hello")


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
