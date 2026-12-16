from machine import Pin, PWM
import time

# Initialize PWM on GP15
buzzer = PWM(Pin(15))

# Note frequencies (in Hz)
NOTES = {
    'A3': 220,
    'B3': 247,
    'C4': 262,
    'E4': 330,
    'A4': 440,
    'B4': 494,
    'C5': 523,
    'E5': 659,
    'REST': 0
}

# Melody: (Note, Duration in seconds)
# "Tu-tu-tu-du, Max Ver-stap-pen"
melody = [
    ('A4', 0.15), ('REST', 0.05),
    ('A4', 0.15), ('REST', 0.05),
    ('A4', 0.15), ('REST', 0.05),
    ('E5', 0.35), ('REST', 0.05),
    ('E5', 0.15), ('REST', 0.05),
    ('E5', 0.20), ('REST', 0.05),
    ('C5', 0.20), ('REST', 0.05),
    ('B4', 0.25), ('REST', 0.25)
]

def play_tone(frequency, duration):
    if frequency == 0:
        buzzer.duty_u16(0)  # Silence
    else:
        buzzer.freq(frequency)
        buzzer.duty_u16(32768)  # 50% duty cycle for clear sound
    time.sleep(duration)

# Loop the melody 4 times
try:
    for _ in range(4):
        for note, duration in melody:
            play_tone(NOTES[note], duration)
finally:
    # Ensure buzzer turns off when finished or stopped
    buzzer.duty_u16(0)
    buzzer.deinit()
