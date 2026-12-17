"""Stand-in for RPi.GPIO so the program also runs without a Raspberry Pi.

It imitates the three ultrasonic sensors while a car reverses into a bay:
- rear: the obstacle moves from 60 cm to 4 cm and back every 20 seconds.
  Every 25 seconds there is no echo for 3 seconds.
- left and right: nothing in range while the rear is farther than 40 cm.
  Inside the bay the car sways between the two sides (left + right = 20 cm).
"""
import math
import time

import config

BCM = "BCM"
OUT = "OUT"
IN = "IN"
LOW = 0
HIGH = 1

pin_states = {}
_started = time.perf_counter()
_sensor_of_trig = {trig: (name, echo) for name, (trig, echo) in config.SENSORS.items()}
_echo_windows = {}   # ECHO pin -> (start, end) of the simulated echo pulse


def _simulated_distances():
    elapsed = time.perf_counter() - _started
    phase = abs(elapsed % 20 - 10) / 10   # 1 -> 0 -> 1
    rear = 4 + phase * 56
    if rear > 40:
        left = right = None
    else:
        left = 10 + 7 * math.sin(elapsed * 2 * math.pi / 9)
        right = 20 - left
    if elapsed % 25 > 22:
        rear = None
    return {"rear": rear, "left": left, "right": right}


def setwarnings(_flag):
    pass


def setmode(_mode):
    pass


def setup(pin, _direction, initial=LOW):
    pin_states[pin] = initial


def output(pin, value):
    falling = pin_states.get(pin) == HIGH and value == LOW
    pin_states[pin] = value
    if falling and pin in _sensor_of_trig:
        name, echo = _sensor_of_trig[pin]
        distance = _simulated_distances().get(name)
        if distance is not None:
            start = time.perf_counter() + 0.0005
            _echo_windows[echo] = (start, start + 2 * distance / config.SPEED_OF_SOUND_CM_S)


def input(pin):   # same name as in RPi.GPIO
    if pin in _echo_windows:
        start, end = _echo_windows[pin]
        return HIGH if start <= time.perf_counter() < end else LOW
    return pin_states.get(pin, LOW)


def cleanup():
    pin_states.clear()
    _echo_windows.clear()


class PWM:
    """Simulated PWM output for a passive buzzer."""

    def __init__(self, pin, frequency_hz):
        self.pin = pin
        self.frequency_hz = frequency_hz
        self.duty_cycle = 0

    def start(self, duty_cycle):
        self.duty_cycle = duty_cycle

    def ChangeDutyCycle(self, duty_cycle):   # same name as in RPi.GPIO
        self.duty_cycle = duty_cycle

    def ChangeFrequency(self, frequency_hz):   # same name as in RPi.GPIO
        self.frequency_hz = frequency_hz

    def stop(self):
        self.duty_cycle = 0
