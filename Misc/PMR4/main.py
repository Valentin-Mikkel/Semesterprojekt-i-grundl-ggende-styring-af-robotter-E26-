from stepper_motor import StepperMotor
from machine import ADC, Pin
import network
import time
import socket
import _thread


direction = "undecided"
emergency_stop_active = False
command = "no command"
current_speed = 1
delay = 0.008


emg_btn = Pin(8, Pin.IN, Pin.PULL_UP)

motors = StepperMotor(pwm_pct=0.40, frequency=18_000)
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




step = 8
degree = 25

'''
while True:
    y = ysen.read_u16()
    x = xsen.read_u16()

    if x >= 60000:
        print("emergency stop")
        motors.stop()
        stop = True
        while x >= 60000:
            x = xsen.read_u16()
            print(x)
        while stop:
            x = xsen.read_u16()
            print(x)
            if x >= 60000:
                while x >= 60000:
                    x = xsen.read_u16()
                stop = False

    if y >= 28000:
        direction = "right"
        delay = 0.001
        driveleft(degree, delay)
    elif y <= 18000:
        direction = "left"
        delay = 0.001
        driveright(degree, delay)
    elif 28000 <= x <= 60000:
        direction = "backwards"
        delay = 0.001
        drivebackward(step, delay)
    elif x <= 18000:
        direction = "forward"
        delay = 0.001
        driveforward(step, delay)

    output = f"x = {x} | y = {y} | direction {direction}"
    print(output)
    '''

ap = network.WLAN(network.AP_IF) # create access point interface
ap.config(ssid="RobtekGroup6", password="RobtekGroup1234") # set the SSID and password
ap.active(True) # activating the access point

while not ap.active(): # wait until the access point is active
    pass

print("Wireless transmitter is active. Network config:", ap.ifconfig()[0])

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM) # create a UDP socket - User Datagram Protocol
sock.bind(("0.0.0.0", 1000)) # bind the socket to all available interfaces on port 1000
sock.setblocking(False) # set the socket to non-blocking mode

print("Wireless transmitter is listening...")



while True:
    try:
        data, addr = sock.recvfrom(1024) # receive data from the socket, with a buffer size of 1024 bytes
        command = data.decode().strip() # decode the received data from bytes to string and remove any leading/trailing whitespace
    except OSError: # catch any OSError exceptions that may occur during the socket operation
        pass

# emg. button handler
    if emg_btn.value() == 0:
        if not emergency_stop_active:
            print("Emergency stop")
        motors.stop()
        break

# speed controll handler
    if command == "change speed":
        if current_speed == 1:
            current_speed = 2
            delay = 0.004
            steps = 16
        elif current_speed == 2:
            current_speed = 3
            delay = 0.001
            steps = 64
        elif current_speed == 3:
            current_speed = 1
            delay = 0.008
            step = 8
        command = "no command"  # Reset command after changing speed

# command handler for driving and turning commands
    elif command == "Drive Forward":
        direction = "forward"
        driveforward(step, delay)


    elif command == "Drive Backward":
        direction = "backwards"
        drivebackward(step, delay)

    elif command == "Turn Left":
        direction = "left"
        turnLeft(degree, delay)

    elif command == "Turn Right":
        direction = "right"
        turnRight(degree, delay)

    elif command == "drive left":
        direction = "forwardleft"
        driveside(step, direction, delay)

    elif command == "drive right":
        direction = "forwardright"
        driveside(step, direction, delay)

    elif command == "backward left":
        direction = "backwardleft"
        driveside(step, direction, delay)

    elif command == "backward right":
        direction = "backwardright"
        driveside(step, direction, delay)

    elif command == "no command":
        motors.stop()

    else:
        print("Unknown command received:", command)
        motors.stop()





