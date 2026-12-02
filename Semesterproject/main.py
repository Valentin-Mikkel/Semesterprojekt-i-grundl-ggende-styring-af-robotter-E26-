from stepper_motor import StepperMotor
from machine import ADC, Pin
import time




delay = 0.001
steeps = 64




motors = StepperMotor(pwm_pct=0.60, frequency=18_000, mode="full")
motors.set_step_mode("half_step_x_axis", microsteps=4)

def driveforward(steps, delay):
    motors.move_stepper(steps, "forward", delay=delay)

def drivebackward(steps, delay):
    motors.move_stepper(steps, "backward", delay=delay)

def turnLeft(degree, delay):
    motors.move_stepper(step, "left", delay=delay)

def turnRight(degree, delay):
    motors.move_stepper(step, "right", delay=delay)

def distanceforward(distance, delay):
    steps = motors.move_distance(distance)
    motors.move_stepper(steps, "forward", delay=delay)

def distancebackward(distance, delay):
    steps = motors.move_distance(distance)
    motors.move_stepper(steps, "backward", delay=delay)

def driveside(steps, direction, delay):
    motors.move_stepper(steps, direction, delay=delay)



while True:
    start_time = time.ticks_ms()
    distanceforward(100, delay)
    elapsed_ms = time.ticks_diff(time.ticks_ms(), start_time)
    print("Drive time:", elapsed_ms, "ms")
    motors.stop()
    break
