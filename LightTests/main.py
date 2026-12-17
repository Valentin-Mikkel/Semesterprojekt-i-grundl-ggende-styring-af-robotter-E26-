from machine import ADC, Pin, PWM
import time

leftldr = ADC(26)
rightldr = ADC(27)
interldr = ADC(28)

while True:
    left = leftldr.read_u16()
    right = rightldr.read_u16()
    inter = interldr.read_u16()

    print(left, right, inter)

    time.sleep(0.25)
    
'''
powercontrol = PWM(Pin('GP22', Pin.OUT))
PWM_pct = 0.6
powercontrol.freq(22000)
powercontrol.duty_u16(int(PWM_pct * 65535))

while True:
    print("ON")
    print("OFF")
    pass
'''


