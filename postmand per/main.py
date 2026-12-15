import _thread

from stepper_motor import StepperMotor
from machine import ADC, Pin
import time

magnet = Pin('GP12', Pin.OUT)
magnet.off()

motors = StepperMotor(pwm_pct=0.40, frequency=18_000)
motors.set_step_mode("half_step_x_axis", microsteps=4)

leftlight = ADC(26)
rightlight = ADC(27)
intercept = ADC(28)

leftsen = leftlight.read_u16()
rightsen = rightlight.read_u16()
inter = intercept.read_u16()

thresholdright = 40000
thresholdleft = 40000
step = 8
delay = 0.001

def updatelight():
    global leftsen, rightsen, inter
    while True:
        leftsen = leftlight.read_u16()
        rightsen = rightlight.read_u16()
        inter = intercept.read_u16()
        time.sleep(0.001)

def findintercept():
    while inter >= 20000:#CHECK VALUE!!!
        if leftsen >= thresholdleft and rightsen >= thresholdright:
            motors.move_stepper(step, "forward", delay=delay)
        elif leftsen < thresholdleft:
            motors.move_stepper(step, "left", delay=delay)
        elif rightsen < thresholdright:
            motors.move_stepper(step, "right", delay=delay)

def forward(cm=6):
    steps = int(round(motors.move_distance(cm)))
    motors.move_stepper(steps, "forward", delay=delay)

def right(degree=30):
    steps = motors.turn(degree)
    motors.move_stepper(steps, "right", delay=delay)
    while rightsen <= thresholdright and leftsen <= thresholdleft:
        motors.move_stepper(step, "right", delay=delay)

def left(degree=30):
    steps = motors.turn(degree)
    motors.move_stepper(steps, "left", delay=delay)
    while rightsen <= thresholdright and leftsen <= thresholdleft:
        motors.move_stepper(step, "left", delay=delay)

def turnaround(degree=120, cm=5):
    steps = motors.turn(degree)
    back = int(round(motors.move_distance(cm)))
    motors.move_stepper(back, "backward", delay=delay)
    motors.move_stepper(steps, "right", delay=delay)
    while rightsen <= thresholdright and leftsen <= thresholdleft:
        motors.move_stepper(step, "right", delay=delay)

def deliver():
    forward()
    findintercept()
    magnet.off()
    time.sleep(0.1)
    turnaround()

def pickup():
    magnet.on()
    forward(5)
    time.sleep(0.1)
    turnaround()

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

currentnode = "ST"
_thread.start_new_thread(updatelight, ())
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

    print(sequence[i])
    findintercept()