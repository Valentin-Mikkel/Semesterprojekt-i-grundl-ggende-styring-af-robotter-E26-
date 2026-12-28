import _thread
from stepper_motor import StepperMotor
from machine import ADC, Pin, PWM
import time
# ALL MANUAL VARIABLE SETTINGS
#thresholds
thresholdright = 58000
thresholdleft = 58000
thresholdinter = 20000

#motors
step = 8
delay = 0.001

#magnet
PWMpct = 1
PWMpctLeast = 0.6

#turn logic
interceptForward = 15

#pins and pin/motorrelated
powercontrol = PWM(Pin('GP22', Pin.OUT))
powercontrol.freq(22000)
powercontrol.duty_u16(0)

#Configure stepper motor settings
motors = StepperMotor(pwm_pct=0.40, frequency=18_000)
motors.set_step_mode("half_step_x_axis", microsteps=4)

#Sensors connected to ADC pins
leftlight = ADC(26)
rightlight = ADC(27)
intercept = ADC(28)

#Read data from sensors
leftsen = leftlight.read_u16()
rightsen = rightlight.read_u16()
inter = intercept.read_u16()

#Turn magnet on and off to pick up and drop off packages
def magnetFullPower():
    powercontrol.duty_u16(int(PWMpct * 65535))

def magnetLowPower():
    powercontrol.duty_u16(int(PWMpctLeast * 65535))

def magnetOff():
    powercontrol.duty_u16(0)

#Update light data from each sensor, with a delay on 0.001 for every update
def updatelight():
    global leftsen, rightsen, inter
    while True:
        leftsen = leftlight.read_u16()
        rightsen = rightlight.read_u16()
        inter = intercept.read_u16()
        time.sleep(0.001)

#Depending on the data collected from each sensor move a specific direction if over or under threshold
def findintercept():
    while inter >= thresholdinter:#CHECK VALUE!!!
        if leftsen >= thresholdleft and rightsen >= thresholdright:
            motors.move_stepper(step, "forward", delay=delay)
        elif leftsen < thresholdleft:
            motors.move_stepper(step, "right", delay=delay)
        elif rightsen < thresholdright:
            motors.move_stepper(step, "left", delay=delay)
        elif rightsen < thresholdright and leftsen >= thresholdleft:
            motors.move_stepper(step, "right", delay=delay)
        time.sleep(0.01)

#Move a specific length forward and convert it to steps, print the value
def forward(cm=3):
    steps = int(round(motors.move_distance(cm)))
    motors.move_stepper(steps, "forward", delay=delay)
    print(cm)

#Turn a specific degree with magnet turned on. Turn the magnet on low when right sensor value is
#equal or higher than threshold for right sensor
def right(degree=70):
    forward(interceptForward)
    magnetFullPower()
    steps = motors.turn(degree)
    motors.move_stepper(steps, "right", delay=delay)
    print(steps)
    while rightsen >= thresholdright:
        motors.move_stepper(step, "right", delay=delay)
    magnetLowPower()

#The same as above goes for the left sensor
def left(degree=70):
    forward(interceptForward)
    magnetFullPower()
    steps = motors.turn(degree)
    motors.move_stepper(steps, "left", delay=delay)
    print(steps)
    while leftsen >= thresholdleft:
        motors.move_stepper(step, "left", delay=delay)
    magnetLowPower()

#Turn around using a specific set degree and length.
#Use direction right for motor turn value here set to 150 degrees
def turnaround(degree=150, cm=5):
    steps = motors.turn(degree)
    back = int(round(motors.move_distance(cm)))
    motors.move_stepper(back, "backward", delay=delay)
    motors.move_stepper(steps, "right", delay=delay)
    while rightsen >= thresholdright:
        motors.move_stepper(step, "right", delay=delay)

#How the delivery is done. When reaching destination magnet turns off, then a 0.1 delay and use the turnaround
def deliver():
    forward()
    findintercept()
    magnetOff()
    time.sleep(0.1)
    turnaround()

#How pickup is done. When at pickup station, magnet is on full power to make sure it can pick up the package.
#Goes forward to reach package, after delay use the turnaround function
#Magnet is on low, not completely off, just to hold the package
def pickup():
    magnetFullPower()
    forward(5)
    time.sleep(0.1)
    turnaround()
    magnetLowPower()

#main
#A sequence over the track course with a hardcoded route for the robot to follow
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
