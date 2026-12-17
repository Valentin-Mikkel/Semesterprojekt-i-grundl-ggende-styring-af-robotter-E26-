import _thread
from stepper_motor import StepperMotor
from machine import ADC, Pin, PWM
import time
# ALL MANUAL VARIABLE SETTINGS
#thresholds
thresholdright = 58000
thresholdleft = 56000
thresholdinter = 11500

#motors
step = 8
delay = 0.001

#magnet
PWMpct = 1
PWMpctLeast = 0.6

#turn logic
interceptForward = 30

#pins and pin/motorrelated
powercontrol = PWM(Pin('GP22', Pin.OUT))
powercontrol.freq(22000)
powercontrol.duty_u16(0)

motors = StepperMotor(pwm_pct=0.20, frequency=18_000)
motors.set_step_mode("half_step_x_axis")

leftlight = ADC(26)
rightlight = ADC(27)
intercept = ADC(28)

leftsen = leftlight.read_u16()
rightsen = rightlight.read_u16()
inter = intercept.read_u16()

def magnetFullPower():
    powercontrol.duty_u16(int(PWMpct * 65535))

def magnetLowPower():
    powercontrol.duty_u16(int(PWMpctLeast * 65535))

def magnetOff():
    powercontrol.duty_u16(0)

def updatelight():
    global leftsen, rightsen, inter
    while True:
        leftsen = leftlight.read_u16()
        rightsen = rightlight.read_u16()
        inter = intercept.read_u16()
        time.sleep(0.001)

def findintercept():
    global leftsen, rightsen, inter
    while inter >= thresholdinter:
        if leftsen >= thresholdleft and rightsen >= thresholdright:
            motors.move_stepper(step, "forward", delay=delay)
        elif leftsen < thresholdleft and rightsen >= thresholdright:
            motors.move_stepper(step, "left", delay=delay)
        elif rightsen < thresholdright and leftsen >= thresholdleft:
            motors.move_stepper(step, "right", delay=delay)
        else:
            motors.move_stepper(step, "forward", delay=delay)
        time.sleep(0.01)

def forward(cm=6):
    steps = int(round(motors.move_distance(cm)))
    motors.move_stepper(steps, "forward", delay=delay)
    print(cm)

def right(degree=70):
    forward(interceptForward)
    magnetFullPower()
    steps = motors.turn(degree)
    motors.move_stepper(steps, "right", delay=delay)
    print(steps, rightsen)
    while rightsen >= thresholdright:
        motors.move_stepper(step, "right", delay=delay)
        print(rightsen)
        time.sleep(0.01)
    magnetLowPower()

def left(degree=70):
    forward(interceptForward)
    magnetFullPower()
    steps = motors.turn(degree)
    motors.move_stepper(steps, "left", delay=delay)
    print(steps)
    while leftsen >= thresholdleft:
        motors.move_stepper(step, "left", delay=delay)
        time.sleep(0.01)
    magnetLowPower()

def turnaround(degree=150, cm=5):
    steps = motors.turn(degree)
    back = int(round(motors.move_distance(cm)))
    motors.move_stepper(back, "backward", delay=delay)
    motors.move_stepper(steps, "right", delay=delay)
    while rightsen >= thresholdright:
        motors.move_stepper(step, "right", delay=delay)

def deliver():
    forward()
    findintercept()
    magnetOff()
    time.sleep(0.1)
    turnaround()

def pickup():
    magnetFullPower()
    forward(5)
    time.sleep(0.1)
    turnaround()
    magnetLowPower()

#main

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

_thread.start_new_thread(updatelight, ())
print(inter)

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

    print(sequence[i], leftsen, rightsen, inter)
    findintercept()
