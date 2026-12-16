from stepper_motor import StepperMotor
from machine import freq
import time
import _thread
from Lightcollectingdata import LightCollectingData as LDR

freq(250_000_000)  # Set CPU frequency to 250 MHz for better performance
delay = 0.001
steeps = 4

left_threshold = 62510
mid_threshold = 60318
right_threshold = 63615

# Relative contrast line detection (commented out while using LEDs + single threshold)
# left_offset = 0
# mid_offset = 4000
# right_offset = 8000
# contrast = 6500  # how much darker than the brightest sensor counts as black


extra_every = 4

start_delay = 0.0016   # safe standstill start speed at 250 MHz
min_delay = 0.0006     # top speed on straights (lower this gradually!)
accel_step = 0.000015  # how fast it speeds up per loop
decel_step = 0.00003   # how fast it slows down for sharp turns
current_delay = start_delay
nudge_delay = 0.0010  # delay for gentle nudges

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
last_turn = None

while True:
    left, mid, right = ldr.read_light_values()
    l, m, r = is_black(left, left_threshold), is_black(mid, mid_threshold), is_black(right, right_threshold)
    if m and (l == r):  # centered -> drive straight
        current_delay = max(min_delay, current_delay - accel_step)
        driveforward(steeps, current_delay)
    elif l and m:  # slightly off -> gentle nudge
        driveside(steeps, "forwardleft", max(current_delay, nudge_delay), extra_every=12)
        last_turn = "forwardleft"
    elif r and m:
        driveside(steeps, "forwardright", max(current_delay, nudge_delay), extra_every=12)
        last_turn = "forwardright"
    elif l: # middle lost the line -> sharp round turn
        current_delay = start_delay
        driveside(steeps, "forwardleft", current_delay, extra_every=2)
        last_turn = "forwardleft"
    elif r:
        current_delay = start_delay
        driveside(steeps, "forwardright", current_delay, extra_every=2)
        last_turn = "forwardright"
    elif last_turn is not None:  # all white -> sharp recovery
        current_delay = start_delay
        driveside(steeps, last_turn, current_delay, extra_every=1)
    else:
        motors.stop()
        current_delay = start_delay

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

