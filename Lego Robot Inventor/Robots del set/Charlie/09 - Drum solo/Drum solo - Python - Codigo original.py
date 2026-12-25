from mindstorms import MSHub, Motor, MotorPair
from mindstorms.control import wait_for_seconds, Timer

hub = MSHub()
motor_pair_arms = MotorPair('B', 'F')
left_arm = Motor('B')
right_arm = Motor('F')

# {Comment 1}
animation = {
    'Blinking':
        ['77077:00000:99099:99099:00000']*5 +
        ['77077:00000:00000:77077:00000',
         '77077:00000:00000:00000:00000',
         '77077:00000:00000:88088:00000'] +
        ['77077:00000:99099:99099:00000']*8,
    'Cool':
        ['00000:77077:99999:99099:00000',
         '77000:00077:99999:99099:00000']*2 +
        ['00000:77077:00000:99999:99099',
         '00077:77000:99999:99099:00000']*2
}

cool_eyes = '77077:00000:99999:99099:00000'

# {Comment 2}
def calibrate():
    timer = Timer()
    timer.reset()
    left_arm.start_at_power(70)
    right_arm.start_at_power(-70)
    wait_for_seconds(0.25)
    while left_arm.get_speed() > 15 and timer.now() < 1:
        pass
    left_arm.stop()
    while right_arm.get_speed() < -15 and timer.now() < 1:
        pass
    right_arm.stop()
    wait_for_seconds(0.2)
    right_arm.set_degrees_counted(right_arm.get_position() - 360)
    right_arm.run_to_degrees_counted(0, 30)
    left_arm.set_degrees_counted(left_arm.get_position())
    left_arm.run_to_degrees_counted(0, 30)

# {Comment 3}
def play_drums(bars, tempo):
    if bars == 0 or tempo == 0:
        return
    stroke = {
        'soft': (50, 55),
        'hard': (60, 66),
        'lift': (-45, -38),
        'stop': (0, 0)
    }
    rhythm = [
        ('hard', 'lift'),
        ('lift', 'stop'),
        ('soft', 'stop'),
        ('lift', 'stop'),
        ('soft', 'hard'),
        ('lift', 'lift'),
        ('soft', 'stop'),
        ('lift', 'stop')
    ]*bars
    rhythm[-1] = ('lift', 'soft')
    delay = 15/tempo
    factor = max(0.7, min(tempo/110, 1.4))
    for hihat, snare in rhythm:
        left_power = round(stroke[hihat][0]*factor)
        right_power = round(stroke[snare][1]*factor)
        motor_pair_arms.start_tank_at_power(left_power, right_power)
        wait_for_seconds(delay)
    motor_pair_arms.stop()

hub.status_light.off()
hub.light_matrix.set_orientation('right')
hub.light_matrix.show(cool_eyes)
calibrate()
left_arm.run_to_position(15)
right_arm.run_to_position(345)
hub.speaker.play_sound('1234')
hub.light_matrix.start_animation(animation['Cool'], 5, True)

# {Comment 4}
play_drums(4, 80)
hub.light_matrix.start_animation(animation['Cool'], 8, True)
wait_for_seconds(0.2)
play_drums(4, 130)
left_arm.run_to_position(15)
right_arm.run_to_position(345)

# {Comment 5}
for _ in range(8):
    wait_for_seconds(0.1)
    motor_pair_arms.start_tank_at_power(-50, 50)
    wait_for_seconds(0.1)
    motor_pair_arms.start_tank_at_power(50, -50)

hub.speaker.start_sound('Yes')
hub.light_matrix.start_animation(animation['Blinking'], 8, True, 'overlay')
wait_for_seconds(0.3)
left_arm.run_to_position(0)
right_arm.run_to_position(0)
