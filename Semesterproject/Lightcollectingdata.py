from machine import ADC
import time

#Make class for collecting the light data.
#Use the ADC pins 28, 26 and 27
class LightCollectingData:
    def __init__(self, left_pin=28, right_pin=26, mid_pin=27):
        #Connect to 3 ldr sensors to the ADC pins
        self.leftldr = ADC(left_pin)
        self.rightldr = ADC(right_pin)
        self.midldr = ADC(mid_pin)

    #Read the values from the sensors and return their value
    def read_light_values(self):
        left = self.leftldr.read_u16()
        right = self.rightldr.read_u16()
        mid = self.midldr.read_u16()
        return left, mid, right

    #While reading the value, print them with a delay set to 0.25
    def print_light_values(self):
        while True:
            left, mid, right = self.read_light_values()
            print(left, mid, right)
            time.sleep(0.25)