from machine import ADC
import time

leftldr = ADC(26)
rightldr = ADC(27)

while True:
    left = leftldr.read_u16()
    right = rightldr.read_u16()

    print(left, right)

    time.sleep(0.25)

