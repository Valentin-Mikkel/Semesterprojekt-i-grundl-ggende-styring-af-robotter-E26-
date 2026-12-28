from stepper_motor import StepperMotor
from machine import freq
import time
import _thread
from Lightcollectingdata import LightCollectingData as LDR

freq(250_000_000)  # Set CPU frequency to 250 MHz for better performance
delay = 0.001
steeps = 4

left_threshold = 61200
mid_threshold = 61400
right_threshold = 62200

# Relative contrast line detection (commented out while using LEDs + single threshold)
# left_offset = 0
# mid_offset = 4000
# right_offset = 8000
# contrast = 6500  # how much darker than the brightest sensor counts as black


extra_every = 4

start_delay = 0.0020   # safe standstill start speed at 250 MHz (500 steps/s)
min_delay = 0.00055
current_delay = start_delay
nudge_delay = 0.0007  # delay for gentle nudges
curve_delay = 0.00085
turn_delay = 0.0011
recovery_delay = 0.0012


# top speed on straight s (1800 steps/s)
max_speed = 1800       # top speed in steps/s
accel_sps = 90         # linear speed increase per centered loop (steps/s)
decel_sps = 350        # linear speed decrease per sharp-turn loop (steps/s)
accel_step = 0.000035  # how fast it speeds up per loop
decel_step = 0.00003   # how fast it slows down for sharp turns



is_black_margin = 1000  # margin for detecting black line (adjust as needed)



test = False
ldr = LDR()

motors = StepperMotor(pwm_pct=0.40, frequency=18_000, mode="full", extra_every=extra_every)

# test loop
'''
for d in [0.0020, 0.0016, 0.0010, 0.0007, 0.0005]:
    motors._update_pwm(d)
    print(d, "->", round(motors.val / 65535, 3))
motors.stop()
raise SystemExit
'''

def driveforward(steps, delay):
    motors.move_stepper(steps, "forward", delay=delay)

def drivebackward(steps, delay):
    motors.move_stepper(steps, "backward", delay=delay)

def turnLeft(degree, delay):
    motors.move_stepper(motors.turn(degree), "left", delay=delay)

def turnRight(degree, delay):
    motors.move_stepper(motors.turn(degree), "right", delay=delay)

def distanceforward(distance, delay):
    steps = motors.move_distance(distance)
    motors.move_stepper(steps, "forward", delay=delay)

def distancebackward(distance, delay):
    steps = motors.move_distance(distance)
    motors.move_stepper(steps, "backward", delay=delay)

def driveside(steps, direction, delay, extra_every=None):
    motors.move_stepper(steps, direction, delay=delay, extra_every=extra_every)

def is_black(value, threshold):
    return value < threshold

# def detect_line(left, mid, right):
#     l_adj = left + left_offset
#     m_adj = mid + mid_offset
#     r_adj = right + right_offset
#     brightest = max(l_adj, m_adj, r_adj)
#     return (
#         (brightest - l_adj) >= contrast,
#         (brightest - m_adj) >= contrast,
#         (brightest - r_adj) >= contrast,
#     )

ldr = LDR()
nudge_count = 0
last_turn = None

try:
    while True:
        left, mid, right = ldr.read_light_values()
        l, m, r = is_black(left, left_threshold), is_black(mid, mid_threshold), is_black(right, right_threshold)
        if m and (l == r):  # centered -> drive straight
            nudge_count = 0
            driveforward(steeps, current_delay)
            speed = min(max_speed, (1 / current_delay) + accel_sps)
            current_delay = 1 / speed
        elif l and m:  # slightly off -> gentle nudge / curve
            if last_turn == "forwardleft":
                nudge_count += 1
            else:
                nudge_count = 1

            if nudge_count >= 4:
                driveside(steeps, "forwardleft", max(current_delay, curve_delay), extra_every=4)
            else:
                driveside(steeps, "forwardleft", max(current_delay, nudge_delay), extra_every=12)
            last_turn = "forwardleft"

        elif r and m:
            if last_turn == "forwardright":
                nudge_count += 1
            else:
                nudge_count = 1

            if nudge_count >= 4:
                driveside(steeps, "forwardright", max(current_delay, curve_delay), extra_every=4)
            else:
                driveside(steeps, "forwardright", max(current_delay, nudge_delay), extra_every=12)
            last_turn = "forwardright"
        elif l:  # middle lost the line -> sharp round turn
            speed = max(1 / turn_delay, (1 / current_delay) - decel_sps)
            current_delay = 1 / speed
            driveside(steeps, "forwardleft", current_delay, extra_every=2)
            last_turn = "forwardleft"
        elif r:
            speed = max(1 / turn_delay, (1 / current_delay) - decel_sps)
            current_delay = 1 / speed
            driveside(steeps, "forwardright", current_delay, extra_every=2)
            last_turn = "forwardright"
        elif last_turn is not None:  # all white -> sharp recovery
            current_delay = recovery_delay
            driveside(steeps, last_turn, current_delay, extra_every=1)
        else:
            motors.stop()
            current_delay = start_delay
            nudge_count = 0
finally:
    motors.stop()

'''


# test while loop for speed
while True:

    ldr.print_light_values()



    start_time = time.ticks_ms()
    distanceforward(100, delay)
    end_time = time.ticks_ms()
    print(f"Time taken: {end_time - start_time} ms")
    motors.stop()
    break
    '''

