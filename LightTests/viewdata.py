import serial
import matplotlib.pyplot as plt
import numpy as np

pico = serial.Serial('COM7', 115200, timeout=1)

leftx = np.array([1, 2, 3])
lefty = np.array([0, 0, 0])

rightx = np.array([1, 2, 3])
righty = np.array([0, 0, 0])

leftcount = 0
rightcount = 0

def leftlightdata(left):
    global lefty, leftcount
    # Read raw 16-bit analog value (0 to 65535)
    lefty[leftcount] = left
    leftcount += 1
    if leftcount == 3:
        leftcount = 0

def rightlightdata(right):
    global rightcount, righty
    # Read raw 16-bit analog value (0 to 65535)
    righty[rightcount] = right
    rightcount += 1
    if rightcount == 3:
        rightcount = 0

plt.ion()

leftplot = plt.plot(leftx, lefty)[0]
rightplot = plt.plot(rightx, righty)[0]

plt.ylim(0, 1000)

while True:
    line = pico.readline().decode().strip()

    if line:
        try:
            left, right = map(int, line.split())

            leftlightdata(left)
            rightlightdata(right)

            leftplot.set_ydata(lefty)
            rightplot.set_ydata(righty)

            plt.pause(0.01)

            print("Left:", left, "Right:", right)

        except ValueError:
            pass