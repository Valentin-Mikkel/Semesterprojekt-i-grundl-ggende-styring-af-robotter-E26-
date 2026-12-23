from stepper_motor import StepperMotor
from machine import ADC, Pin, PWM
import time
# ALL MANUAL VARIABLE SETTINGS
#thresholds
<<<<<<< HEAD
thresholdright = 56500
thresholdleft = 54000
thresholdinter = 17000
=======
thresholdright = 58000 #58
thresholdleft = 58000 #58
thresholdinter = 20000 #20
>>>>>>> parent of 2840574 (pre gemeni)

#motors
step = 8
delay = 0.001

#magnet
PWMpct = 1
PWMpctLeast = 0.6

#turn logic
<<<<<<< HEAD
interceptForward = 22
=======
interceptForward = 25
>>>>>>> parent of 2840574 (pre gemeni)

#pins and pin/motorrelated
powercontrol = PWM(Pin('GP16', Pin.OUT))
powercontrol.freq(22000)


motors = StepperMotor(pwm_pct=0.40, frequency=18_000)
motors.set_step_mode("half_step_x_axis", microsteps=4)

leftlight = ADC(26)
rightlight = ADC(27)
intercept = ADC(28)

def magnetFullPower():
    powercontrol.duty_u16(int(PWMpct * 65535))

def magnetLowPower():
    powercontrol.duty_u16(int(PWMpctLeast * 65535))

def magnetOff():
    powercontrol.duty_u16(0)

def read_sensors():
    # Small average reduces PWM noise from the steppers and magnet
    l = r = j = 0
    for _ in range(4):
        l += leftlight.read_u16()
        r += rightlight.read_u16()
        j += intercept.read_u16()
    return l // 4, r // 4, j // 4

#threshold calculations
def calibrate(samples=20):
    l_sum = r_sum = j_sum = 0
    for _ in range(samples):
        l, r, j = read_sensors()
        l_sum += l
        r_sum += r
        j_sum += j
        time.sleep(0.01)
    return l_sum // samples, r_sum // samples, j_sum // samples

# Run once at startup with all 3 sensors over open background
base_l, base_r, base_j = calibrate()
line_drop = 2500   # floor wobble is ~500; hitting the line drops 4,000–12,000+
inter_drop = 900   # j drops ~1,000–1,500 at a junction

thresholdleft = base_l - line_drop
thresholdright = base_r - line_drop
thresholdinter = base_j - inter_drop
print("Base:", base_l, base_r, base_j)
print("Thresholds:", thresholdleft, thresholdright, thresholdinter)

def clear_junction(cm=4):
    # Drive slightly past the current junction before listening for the next one
    forward(cm)
    while True:
        _, _, j = read_sensors()
        if j >= thresholdinter:
            break
        motors.move_stepper(step, "forward", delay=delay)

def findintercept(clear_first=True):
    if clear_first:
        clear_junction(cm=0)  # Avoid stacking extra blind distance on top of forward()

    while True:
        l, r, j = read_sensors()
        if j < thresholdinter:
            print("JUNCTION:", l, r, j)
            break

        drop_l = base_l - l
        drop_r = base_r - r
        if drop_l > line_drop and drop_r <= line_drop:
            motors.move_stepper(step, "left", delay=delay)
        elif drop_r > line_drop and drop_l <= line_drop:
            motors.move_stepper(step, "right", delay=delay)
<<<<<<< HEAD
        elif drop_l > line_drop and drop_r > line_drop and abs(drop_l - drop_r) > 2000:
            # One side is much deeper on the line than the other: steer back
            motors.move_stepper(step, "left" if drop_l > drop_r else "right", delay=delay)
        else:
            motors.move_stepper(step, "forward", delay=delay)
=======
        time.sleep(0.01)
>>>>>>> parent of 2840574 (pre gemeni)

def forward(cm=3):
    steps = int(round(motors.move_distance(cm)))
    motors.move_stepper(steps, "forward", delay=delay)

def right(degree=70, max_search_steps=400):
    forward(interceptForward)
    magnetFullPower()
    steps = motors.turn(degree)
    motors.move_stepper(steps, "right", delay=delay)
<<<<<<< HEAD
    l, r, j = read_sensors()
    searched = 0
    while searched < max_search_steps:
        l, r, j = read_sensors()
        if r < thresholdright:
            return
        motors.move_stepper(step, "right", delay=delay)
        searched += step
    print("turnaround() timed out; last readings:", l, r, j)
=======
    print(steps)
    while rightsen >= thresholdright:
        motors.move_stepper(step, "right", delay=delay)
>>>>>>> parent of 2840574 (pre gemeni)
    magnetLowPower()

def left(degree=70, max_search_steps=400):
    forward(interceptForward)
    magnetFullPower()
    steps = motors.turn(degree)
    motors.move_stepper(steps, "left", delay=delay)
<<<<<<< HEAD
    l, r, j = read_sensors()
    searched = 0
    while searched < max_search_steps:
        l, r, j = read_sensors()
        if r < thresholdright:
            return
        motors.move_stepper(step, "right", delay=delay)
        searched += step
    print("turnaround() timed out; last readings:", l, r, j)
=======
    print(steps)
    while leftsen >= thresholdleft:
        motors.move_stepper(step, "left", delay=delay)
>>>>>>> parent of 2840574 (pre gemeni)
    magnetLowPower()

def turnaround(degree=150, cm=5,  max_search_steps=400):
    steps = motors.turn(degree)
    back = int(round(motors.move_distance(cm)))
    motors.move_stepper(back, "backward", delay=delay)
    motors.move_stepper(steps, "right", delay=delay)
    l, r, j = read_sensors()
    searched = 0
    while searched < max_search_steps:
        l, r, j = read_sensors()
        if r < thresholdright:
            return
        motors.move_stepper(step, "right", delay=delay)
        searched += step
    print("turnaround() timed out; last readings:", l, r, j)

def deliver():
    forward()
    findintercept()
    magnetOff()
    time.sleep(3)
    turnaround()

def pickup():
    magnetFullPower()
    forward(5)
    time.sleep(3)
    turnaround()
    magnetLowPower()

#main
sequence = ["forward", "right", "forward"]
'''
sequence = [
    "forward", "right", "forward", "forward", "pickup",
    "forward", "right", "deliver",
    "left", "forward", "pickup",
    "right", "forward", "forward", "right", "deliver",
    "left", "forward", "forward", "left", "pickup",
    "forward", "forward", "right", "left", "forward", "deliver",
    "forward", "right", "left", "forward", "forward", "pickup",
    "forward", "forward", "right", "left", "right", "right", "deliver",
    "right", "right", "left", "left", "pickup",
    "left", "left", "left", "deliver",
    "right", "right", "right", "pickup",
    "right", "right", "right", "deliver",
    "left", "left", "left", "pickup",
    "left", "left", "right", "right", "deliver",
    "left", "left", "right", "right", "pickup",
    "right", "forward", "right", "left", "right", "left", "deliver",
    "left", "left", "pickup",
    "right", "forward", "forward", "forward", "right", "deliver",
    "forward", "right", "forward", "right", "pickup",
    "right", "right", "left", "forward", "forward", "deliver"]
'''


<<<<<<< HEAD
findintercept(clear_first=True)
=======
_thread.start_new_thread(updatelight, ())
>>>>>>> parent of 2840574 (pre gemeni)
for i in range(len(sequence)):
    if sequence[i] == "forward":
        forward()
    elif sequence[i] == "right":
        right()
    elif sequence[i] == "left":
        left()
    elif sequence[i] == "pickup":
        pickup()
    elif sequence[i] == "deliver":
        deliver()
    l, r, j = read_sensors()
    print(sequence[i], l, r, j)
    findintercept(clear_first=True)