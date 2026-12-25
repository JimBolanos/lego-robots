from mindstorms import MSHub, Motor, MotorPair, ColorSensor, DistanceSensor
from mindstorms.control import Timer

hub = MSHub()
motor_pair = MotorPair('A','B')
dunker_arm_motor = Motor('C')
distance_sensor = DistanceSensor('D')
color_sensor = ColorSensor('E')
timer = Timer()

# {Comment 1}
animation = {
    'Basketball': [
        '18971:89887:89887:89887:18971',
        '89887:89887:89887:18971:11111',
        '89887:89887:18971:11111:11111',
        '89887:18971:11111:11111:11111',
        '18971:11111:11111:11111:11111',
        '18971:11111:11111:11111:11111',
        '89887:18971:11111:11111:11111',
        '89887:89887:18971:11111:11111',
        '89887:89887:89887:18971:11111'
    ],
    'Celebrate': [
        '00000:00000:00000:00000:00900',
        '00000:00000:00000:00900:00800',
        '00000:00000:00900:00800:00700',
        '00000:00000:00900:00500:00300',
        '00000:00000:00900:00100:00100',
        '00000:00600:06960:00600:00100',
        '00000:05750:07970:05750:00100',
        '00000:07970:09990:07970:00100',
        '70807:08980:89898:08980:70807',
        '90809:09890:98689:08980:90909',
        '90809:09690:96569:08680:90909',
        '70907:09190:91919:09190:70907',
        '07070:70907:09090:70907:07070',
        '70907:09090:90909:09090:70907',
        '60806:08080:80808:08080:60806',
        '40704:07070:70707:07070:40704',
        '30603:06060:60606:06060:30603',
        '50505:05050:50505:05050:50505',
        '00000:00000:00000:00000:00000'
    ]
}

hub.light_matrix.start_animation(animation['Basketball'], 8, True, 'overlay')
motor_pair.set_default_speed(50)
dunker_arm_motor.set_default_speed(25)
dunker_arm_motor.run_for_seconds(1)
distance_sensor.light_up_all(100)
motor_pair.start()
timer.reset()

while True:
    distance = distance_sensor.get_distance_cm()
    if distance is None:
        distance = 200
    if distance < 8:
        dunker_arm_motor.run_for_degrees(-110)
        motor_pair.stop()
        hub.speaker.play_sound('Hit')
        break
    if timer.now() > 4:
        motor_pair.stop()

# {Comment 2}
motor_pair.start(speed=-40)
timer.reset()

while True:
    # {Comment 3}
    if color_sensor.get_color() == 'cyan':
        hub.status_light.on('cyan')
        motor_pair.stop()
        dunker_arm_motor.run_for_seconds(0.4, -75)
        break
    if timer.now() > 4:
        motor_pair.stop()

hub.light_matrix.start_animation(animation['Celebrate'], 8, False, 'overlay', True)
hub.speaker.start_sound('Slam dunk')
dunker_arm_motor.run_for_seconds(1)
