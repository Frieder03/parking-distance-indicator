"""Distance measurement with ultrasonic sensors (TRIG/ECHO type, e.g. HC-SR04).

The sensors are named in config.SENSORS: "rear", "left" and "right".
"""
import collections
import statistics
import time

import config
from hardware import GPIO


def _wait_for_level(pin, level, timeout_s):
    """Wait until the pin has the given level. Return the time, or None on timeout."""
    deadline = time.perf_counter() + timeout_s
    while GPIO.input(pin) != level:
        if time.perf_counter() > deadline:
            return None
    return time.perf_counter()


def echo_time_to_cm(echo_time_s):
    """Convert the echo time to a distance. The sound travels there and back."""
    return echo_time_s * config.SPEED_OF_SOUND_CM_S / 2


def read_once(name):
    """Send one ping with one sensor. Return the distance in cm, or None if it is not valid."""
    trig, echo = config.SENSORS[name]

    # ECHO must be low before a new measurement starts.
    if _wait_for_level(echo, GPIO.LOW, config.ECHO_TIMEOUT_S) is None:
        return None

    # A 10 microsecond pulse on TRIG starts the measurement.
    GPIO.output(trig, GPIO.HIGH)
    time.sleep(0.00001)
    GPIO.output(trig, GPIO.LOW)

    # ECHO stays high for as long as the sound is travelling.
    start = _wait_for_level(echo, GPIO.HIGH, config.ECHO_TIMEOUT_S)
    if start is None:
        return None
    end = _wait_for_level(echo, GPIO.LOW, config.ECHO_TIMEOUT_S)
    if end is None:
        return None

    distance = echo_time_to_cm(end - start)
    if config.MIN_DISTANCE_CM <= distance <= config.MAX_DISTANCE_CM:
        return distance
    return None


class Smoother:
    """Median of the last readings of one sensor, so single outliers are ignored."""

    def __init__(self, size=config.MEDIAN_OF_LAST):
        self._readings = collections.deque(maxlen=size)

    def add(self, distance_cm):
        self._readings.append(distance_cm)

    def value(self):
        """The median in cm, or None if most of the last readings were not valid."""
        valid = [d for d in self._readings if d is not None]
        if len(valid) <= len(self._readings) // 2:
            return None
        return statistics.median(valid)
