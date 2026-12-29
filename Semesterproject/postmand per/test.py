from machine import Pin, PWM
#magnet
PWMpct = 1

#pins and pin/motorrelated
powercontrol = PWM(Pin('GP16', Pin.OUT))
powercontrol.freq(22000)

def magnetFullPower():
    powercontrol.duty_u16(int(PWMpct * 65535))

magnetFullPower()
while True:
    pass