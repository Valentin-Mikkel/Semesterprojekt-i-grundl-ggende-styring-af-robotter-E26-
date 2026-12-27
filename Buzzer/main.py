from machine import Pin, PWM
import time

#Use pwm pin 15, connect to GND also
buzzer = PWM(Pin(16))

#Make a dictionary for the notes used. Notes are found from a github library
NOTES = {
    'A5': 880,
    'B5': 988,
    'C6': 1047,
    'E6': 1319,
    'REST': 0
}
#Create the beep sequence for the song, adjust the notes and their duration to match song
melody = [
    #Beeps 1 & 2 ("Tu... tu...")
    ('A5', 0.24), ('REST', 0.08),
    ('A5', 0.24), ('REST', 0.08),

    #Beep 3 ("tu") + shorter pause before Beep 4
    ('A5', 0.24), ('REST', 0.03),

    #Beep 4 ("tu") + longer pause before Beep 5
    ('E6', 0.28), ('REST', 0.52),

    #Beep 5 ("Max" - longer beep) + longer pause before Beep 6
    ('E6', 0.26), ('REST', 0.18),

    #Beep 6 ("Ver")
    ('E6', 0.14), ('REST', 0.04),

    #Beep 7 ("stap" - longer beep)
    ('C6', 0.34), ('REST', 0.04),

    #Beep 8 ("pen")
    ('B5', 0.28), ('REST', 0.25),
]

#Function to play song on buzzer when turned on
#If frequency is 0 buzzer is off
def play_tone(freq, duration):
    if freq == 0:
        buzzer.duty_u16(0)
    else:
        buzzer.freq(freq)
        buzzer.duty_u16(32768)
    time.sleep(duration)
    buzzer.duty_u16(0)

while True: #While the buzzer is activated
    try:
        for _ in range(12): #Play number of times
            for note, duration in melody:
                play_tone(NOTES[note], duration)
    finally:
        buzzer.deinit()
