from machine import ADC
import time

class LightCollectingData:
    def __init__(self, left_pin=28, right_pin=26, mid_pin=27):
        self.leftldr = ADC(left_pin)
        self.rightldr = ADC(right_pin)
        self.midldr = ADC(mid_pin)

    def read_light_values(self):
        left = self.leftldr.read_u16()
        right = self.rightldr.read_u16()
        mid = self.midldr.read_u16()
        return left, right, mid

    def print_light_values(self):
        while True:
            left, mid, right = self.read_light_values()
            print(left, mid, right)
            time.sleep(0.25)