from mindstorms import MSHub, Motor, MotorPair
from mindstorms.control import wait_for_seconds, Timer

hub = MSHub()
left_arm = Motor('B')
right_arm = Motor('F')

# {Comment 1}
animation = {
    'Blinking':
        ['77077:00000:99099:99099:00000']*5 +
        ['77077:00000:00000:77077:00000',
         '77077:00000:00000:00000:00000',
         '77077:00000:00000:88088:00000'] +
        ['77077:00000:99099:99099:00000']*8
}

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

hub.status_light.on('black')
hub.light_matrix.set_orientation('right')
hub.light_matrix.start_animation(animation['Blinking'], 8, True, 'overlay')

# {Comment 3}
calibrate()
wait_for_seconds(3)
hub.speaker.start_sound('Humming')
motor_pair_left = MotorPair('B', 'E')
motor_pair_right = MotorPair('A', 'F')

# {Comment 4}
for _ in range(2):
    right_arm.run_for_degrees(-100)
    right_arm.run_for_degrees(100)
    left_arm.run_for_degrees(100)
    left_arm.run_for_degrees(-100)
hub.speaker.start_sound('Humming')

# {Comment 5}
for _ in range(2):
    motor_pair_right.move(-5, steering=-100)
    motor_pair_right.move(5, steering=-100)
    motor_pair_left.move(-5, steering=100)
    motor_pair_left.move(5, steering=100)

motor_pair = MotorPair('A', 'E')
motor_pair.set_default_speed(80)
motor_pair.move(40, steering=100)
motor_pair.move(40, steering=-100)

right_arm.run_to_position(270, 'counterclockwise')
wait_for_seconds(1)
right_arm.run_for_seconds(1)
hub.speaker.play_sound('Tadaa')
right_arm.run_to_position(0, 'counterclockwise')
