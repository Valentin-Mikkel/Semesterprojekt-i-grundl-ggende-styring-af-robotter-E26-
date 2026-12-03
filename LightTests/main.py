#from machine import Pin, ADC
import _thread
import time
import matplotlib.pyplot as plt
import numpy as np

# Initialize ADC on GP28 (ADC2)
#leftldr = ADC(26)
leftx = np.array([1,2,3])
lefty = np.array([0,0,0])

#rightldr = ADC(27)
rightx = np.array([1,2,3])
righty = np.array([0,0,0])

leftcount = 0
def leftlightdata():
    global lefty, leftcount
    # Read raw 16-bit analog value (0 to 65535)
    #lefty[leftcount] = leftldr.read_u16()
    lefty[leftcount] = lefty[leftcount] + 1
    leftcount += 1
    if leftcount == 3:
        leftcount = 0

rightcount = 0
def rightlightdata():
    global rightcount, righty
    # Read raw 16-bit analog value (0 to 65535)
    #righty[rightcount] = rightldr.read_u16()
    righty[rightcount] = righty[rightcount] + 1
    rightcount += 1
    if rightcount == 3:
        rightcount = 0

end = False

plt.ion()
left = plt.plot(leftx,lefty)[0]
right = plt.plot(rightx,righty)[0]

if __name__ == "__main__":
    while end == False:
        _thread.start_new_thread(leftlightdata, ())
        rightlightdata()

        # removing the older graph
        left.remove()
        right.remove()

        # plotting newer graph
        left = plt.plot(leftx, lefty)[0]
        right = plt.plot(rightx, righty)[0]

        # calling pause function for 0.25 seconds
        plt.pause(0.25)