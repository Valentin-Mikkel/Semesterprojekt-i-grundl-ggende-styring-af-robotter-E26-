import serial
import matplotlib.pyplot as plt
import numpy as np

pico = serial.Serial('COM7', 115200, timeout=1)

datapoints = 10
leftx = np.array(range(datapoints))
lefty = np.array([0] * datapoints)

rightx = np.array(range(datapoints))
righty = np.array([0] * datapoints)

interx = np.array(range(datapoints))
intery = np.array([0] * datapoints)

leftcount = 0
rightcount = 0
intercount = 0

def leftlightdata(left):
    global lefty, leftcount
    # Read raw 16-bit analog value (0 to 65535)
    lefty[leftcount] = left
    leftcount += 1
    if leftcount == datapoints:
        leftcount = 0

def rightlightdata(right):
    global rightcount, righty
    # Read raw 16-bit analog value (0 to 65535)
    righty[rightcount] = right
    rightcount += 1
    if rightcount == datapoints:
        rightcount = 0

def interlightdata(inter):
    global intercount, intery
    # Read raw 16-bit analog value (0 to 65535)
    intery[intercount] = inter
    intercount += 1
    if intercount == datapoints:
        intercount = 0

plt.ion()

leftplot = plt.plot(leftx, lefty)[0]
rightplot = plt.plot(rightx, righty)[0]
interplot = plt.plot(interx, intery)[0]

plt.ylim(0, 65535)

while True:
    line = pico.readline().decode().strip()

    if line:
        try:
            left, right, inter = map(int, line.split())

            leftlightdata(left)
            rightlightdata(right)
            interlightdata(inter)

            leftplot.set_ydata(lefty)
            rightplot.set_ydata(righty)
            interplot.set_ydata(intery)

            #CHEKC FOR WHICH ONE IS WHICH. CABLE MANAGEMENT GO BRRRRRRRRRRRRRRRRRRRRRRR
            if left >= 36000:
                leftcolor = "white"
            elif left <= 32000:
                leftcolor = "black"

            if right >= 45000:
                rightcolor = "white"
            elif right <= 40000:
                rightcolor = "black"



            plt.pause(0.01)

            print("Left:", left, "Right:", right, "inter", inter)

        except ValueError:
            pass