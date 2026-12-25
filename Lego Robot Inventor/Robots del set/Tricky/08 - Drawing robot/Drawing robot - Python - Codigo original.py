from mindstorms import MSHub, Motor, MotorPair

hub = MSHub()
motor_pair = MotorPair('B', 'A')
pen_motor = Motor('C')

motor_pair.set_default_speed(35)
pen_motor.run_to_position(165, 'shortest path')

# {Comment 1}
for _ in range(4):
    pen_motor.run_for_degrees(90)

    # {Comment 2}
    motor_pair.move(10, 'cm')
    pen_motor.run_for_degrees(-90)
    motor_pair.move(170, 'degrees')

    # {Comment 3}
    motor_pair.move(184, 'degrees', steering=-100)
    motor_pair.move(-163, 'degrees')
