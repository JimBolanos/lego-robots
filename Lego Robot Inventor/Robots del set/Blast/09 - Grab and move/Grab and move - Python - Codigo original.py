from mindstorms import MSHub, Motor, MotorPair, ColorSensor
from mindstorms.control import wait_for_seconds, Timer

hub = MSHub()
motor_pair = MotorPair('C', 'A')
left_motor = Motor('C')
right_motor = Motor('A')
claw_motor = Motor('B')
arms_and_head_motor = Motor('D')
color_sensor = ColorSensor('E')

# {Comment 1}
animation = {
    'Scanning': [
        '00000:00000:56789:00000:00000',
        '00000:00000:45698:00000:00000',
        '00000:00000:34987:00000:00000',
        '00000:00000:29876:00000:00000',
        '00000:00000:98765:00000:00000',
        '00000:00000:89654:00000:00000',
        '00000:00000:78943:00000:00000',
        '00000:00000:67892:00000:00000'
    ]
}

# {Comment 2}
def calibrate():
    timer = Timer()
    timer.reset()
    arms_and_head_motor.start_at_power(100)
    wait_for_seconds(0.3)
    while arms_and_head_motor.get_speed() > 50 and timer.now() < 3:
        pass
    arms_and_head_motor.stop()
    wait_for_seconds(0.2)
    hub.motion_sensor.reset_yaw_angle()
    wait_for_seconds(0.1)
    timer.reset()
    arms_and_head_motor.start(-50)
    while hub.motion_sensor.get_yaw_angle() > -42 and timer.now() < 2:
        pass
    arms_and_head_motor.stop()
    wait_for_seconds(0.2)
    arms_and_head_motor.set_degrees_counted(0)

hub.status_light.on('red')
hub.light_matrix.set_orientation('left')
hub.light_matrix.start_animation(animation['Scanning'], 5, True, 'overlay')
calibrate()

# {Comment 3}
right_motor.set_degrees_counted(0)
claw_motor.run_for_seconds(1)
claw_motor.set_degrees_counted(0)
motor_pair.set_default_speed(20)

# {Comment 4}
arms_and_head_motor.run_for_degrees(-80)
hub.speaker.start_sound('Scanning')
motor_pair.start()
color_sensor.wait_until_color('red')
motor_pair.stop()
hub.speaker.play_sound('Target Acquired')
motor_pair.move(-4)
motor_pair.move(3, steering=-100)
arms_and_head_motor.run_for_degrees(-100)
motor_pair.move(6)
hub.speaker.start_sound('Grab')
claw_motor.start_at_power(-50)
wait_for_seconds(0.5)
arms_and_head_motor.run_for_degrees(-200)
motor_pair.move(-8)
left_motor.run_for_degrees(620, 50)
arms_and_head_motor.run_for_degrees(150)
motor_pair.set_default_speed(80)

# {Comment 5}
motor_pair.move(right_motor.get_degrees_counted(), 'degrees')
arms_and_head_motor.run_for_degrees(-100)
claw_motor.run_to_degrees_counted(-50, 75)
arms_and_head_motor.run_for_degrees(250)
motor_pair.move(1, steering=-100)
hub.speaker.play_sound('Mission Accomplished')
