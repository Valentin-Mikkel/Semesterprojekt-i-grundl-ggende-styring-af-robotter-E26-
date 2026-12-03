from stepper_motor import StepperMotor
from machine import ADC, Pin
import time

magnet = Pin('GP12', Pin.OUT)
motors = StepperMotor(pwm_pct=0.40, frequency=18_000)
motors.set_step_mode("half_step_x_axis", microsteps=4)

leftlight = "white"
rightlight = "white"
forwardlight = "white"
step = 8
delay = 0.001

def findintecept():
    global leftlight, rightlight, step
    while leftlight == "white" and rightlight == "white":
        motors.move_stepper(step, "forward", delay=delay)
        leftlight = "black"

def forward(cm=6):
    steps = int(round(motors.move_distance(cm)))
    motors.move_stepper(steps, "forward", delay=delay)

def right(degree=30):
    global forwardlight, rightlight, step
    steps = motors.turn(degree)
    motors.move_stepper(steps, "right", delay=delay)
    while forwardlight != "black":
        motors.move_stepper(step, "right", delay=delay)
        forwardlight = "black"

def left(degree=30):
    global forwardlight, leftlight, step
    steps = motors.turn(degree)
    motors.move_stepper(steps, "left", delay=delay)
    while forwardlight != "black":
        motors.move_stepper(step, "left", delay=delay)
        forwardlight = "black"

def turnaround(degree=120):
    global forwardlight, rightlight, step
    steps = motors.turn(degree)
    motors.move_stepper(steps, "right", delay=delay)
    while forwardlight != "black":
        motors.move_stepper(steps, "right", delay=delay)
        forwardlight = "black"

def deliver():
    forward()
    magnet.off()

def pickup():
    magnet.on()
    steps = motors.move_distance(123) #CHANGE THE FUCKING NUMBER ELSE WE MAKE 9/11 LOOK LIKE A SANDCASTLE INCIDENT
    motors.move_stepper(steps, "forward", delay=delay)

#main
sequence = [
    "forward", "right", "forward", "forward", "pickup","turn around",
    "forward", "right", "deliver", "turn around",
    "left", "forward", "pickup", "turn around",
    "right", "forward", "forward", "right", "deliver","turn around",
    "left", "forward", "forward", "left", "pickup", "turn around",
    "forward", "forward", "right", "left", "forward", "deliver","turn around",
    "forward", "right", "left", "forward", "forward", "pickup", "turn around",
    "forward", "forward", "right", "left", "right", "right", "deliver","turn around",
    "right", "right", "left", "left", "pickup", "turn around",
    "left", "left", "left", "deliver", "turn around",
    "right", "right", "right", "pickup", "turn around",
    "right", "right", "right", "deliver", "turn around",
    "left", "left", "left", "pickup", "turn around",
    "left", "left", "right", "right", "deliver", "turn around",
    "left", "left", "right", "right", "pickup", "turn around",
    "right", "forward", "right", "left", "right", "left", "deliver", "turn around",
    "left", "left", "pickup", "turn around",
    "right", "forward", "forward", "forward", "right", "deliver", "turn around",
    "forward", "right", "forward", "right", "pickup", "turn around",
    "right", "right", "left", "forward", "forward", "deliver", "turn around"]

currentnode = "ST"
for i in range(len(sequence)):
    leftlight = "white"
    rightlight = "white"
    forwardlight = "white"
    if sequence[i] == "forward":
        a = "forward"
        forward()
    elif sequence[i] == "right":
        a = "right"
        right()
    elif sequence[i] == "left":
        a = "left"
        left()
    elif sequence[i] == "turn around":
        a = "[ turn around ]"
        turnaround()
    elif sequence[i] == "pickup":
        pickup()
    elif sequence[i] == "deliver":
        deliver()

    print(sequence[i] + a)
    findintecept()