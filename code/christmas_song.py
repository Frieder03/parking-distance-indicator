"""Play "Jingle Bells" (traditional, public domain) on the buzzer. Stand-alone.

An active buzzer has only one tone, so it plays the rhythm.
A passive buzzer plays the melody: set PASSIVE = True.

Run:   python3 christmas_song.py
Stop:  Ctrl+C
"""
import time

import RPi.GPIO as GPIO

BUZZER_PIN = 19     # GPIO 19 (physical pin 35)
PASSIVE = False     # True for a passive buzzer
BEAT_S = 0.25       # length of one beat in seconds

# Notes in Hz
C, D, E, F, G = 523, 587, 659, 698, 784

# The chorus: (note, length in beats)
SONG = [
    (E, 1), (E, 1), (E, 2),
    (E, 1), (E, 1), (E, 2),
    (E, 1), (G, 1), (C, 1.5), (D, 0.5), (E, 4),
    (F, 1), (F, 1), (F, 1.5), (F, 0.5),
    (F, 1), (E, 1), (E, 1), (E, 0.5), (E, 0.5),
    (E, 1), (D, 1), (D, 1), (E, 1), (D, 2), (G, 2),
]

GPIO.setwarnings(False)
GPIO.setmode(GPIO.BCM)
GPIO.setup(BUZZER_PIN, GPIO.OUT, initial=GPIO.LOW)
pwm = GPIO.PWM(BUZZER_PIN, 440) if PASSIVE else None
if pwm:
    pwm.start(0)

try:
    for note, beats in SONG:
        length = beats * BEAT_S
        if pwm:
            pwm.ChangeFrequency(note)
            pwm.ChangeDutyCycle(50)
        else:
            GPIO.output(BUZZER_PIN, GPIO.HIGH)
        time.sleep(length * 0.85)       # the note

        if pwm:
            pwm.ChangeDutyCycle(0)
        else:
            GPIO.output(BUZZER_PIN, GPIO.LOW)
        time.sleep(length * 0.15)       # short gap before the next note
except KeyboardInterrupt:
    print("\nStopped.")
finally:
    if pwm:
        pwm.stop()
    GPIO.output(BUZZER_PIN, GPIO.LOW)
    GPIO.cleanup()
