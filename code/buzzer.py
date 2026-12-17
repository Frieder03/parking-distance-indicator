"""Buzzer: silent when far away, beeps faster when closer, continuous when red.

The beeping runs in a background thread, so its rhythm stays steady while the
main loop is busy measuring.
"""
import threading
import time

import config
from hardware import GPIO

_POLL_S = 0.01
_PASSIVE = config.BUZZER_TYPE == "passive"
_ON = GPIO.LOW if config.BUZZER_ACTIVE_LOW else GPIO.HIGH
_OFF = GPIO.HIGH if config.BUZZER_ACTIVE_LOW else GPIO.LOW
_OFF_DUTY = 100 if config.BUZZER_ACTIVE_LOW else 0

# "Jingle Bells" (traditional, public domain), the chorus.
# Each note: (frequency in Hz, length in beats). A passive buzzer plays the
# melody; an active buzzer has only one tone, so it plays the rhythm.
_E, _F, _G, _C, _D = 659, 698, 784, 523, 587
JINGLE_BELLS = [
    (_E, 1), (_E, 1), (_E, 2),
    (_E, 1), (_E, 1), (_E, 2),
    (_E, 1), (_G, 1), (_C, 1.5), (_D, 0.5), (_E, 4),
    (_F, 1), (_F, 1), (_F, 1.5), (_F, 0.5),
    (_F, 1), (_E, 1), (_E, 1), (_E, 0.5), (_E, 0.5),
    (_E, 1), (_D, 1), (_D, 1), (_E, 1), (_D, 2), (_G, 2),
]
BEAT_S = 0.25           # length of one beat
_SONG_PAUSE_S = 1.0     # pause before the song starts again


def beep_interval(distance_cm, level):
    """Seconds between beeps, 0 for a continuous tone, None for silence."""
    if level == "red":
        return 0
    if level != "yellow":
        return None
    span = config.YELLOW_BELOW_CM - config.RED_BELOW_CM
    fraction = min(max((distance_cm - config.RED_BELOW_CM) / span, 0), 1)
    return config.BEEP_FASTEST_S + fraction * (config.BEEP_SLOWEST_S - config.BEEP_FASTEST_S)


class Buzzer:
    def __init__(self):
        self.enabled = True     # can be switched off, e.g. later from the web interface
        self._interval = None
        self._song = None       # a melody that is playing, see play_song()
        self._stop = threading.Event()
        self._pwm = None
        if _PASSIVE:
            self._pwm = GPIO.PWM(config.PIN_BUZZER, config.BUZZER_FREQUENCY_HZ)
            self._pwm.start(_OFF_DUTY)
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def update(self, distance_cm, level):
        """Set the beep rhythm for the latest measurement."""
        self._interval = beep_interval(distance_cm, level) if self.enabled else None

    def play_song(self, notes):
        """Play a melody again and again instead of the warning beeps."""
        self._song = notes if self.enabled else None

    def stop_song(self):
        """Go back to the normal warning beeps."""
        self._song = None

    def close(self):
        """Stop the background thread and silence the buzzer."""
        self._stop.set()
        self._thread.join()
        self._sound(False)
        if self._pwm is not None:
            self._pwm.stop()

    def _sound(self, on, frequency_hz=config.BUZZER_FREQUENCY_HZ):
        if self._pwm is not None:
            if on:
                self._pwm.ChangeFrequency(frequency_hz)
            self._pwm.ChangeDutyCycle(50 if on else _OFF_DUTY)
        else:
            GPIO.output(config.PIN_BUZZER, _ON if on else _OFF)

    def _song_wait(self, song, seconds):
        """Wait, but return False at once if the song was switched off."""
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if self._stop.is_set() or self._song is not song or not self.enabled:
                return False
            self._stop.wait(min(_POLL_S, end - time.monotonic()))
        return True

    def _play_song_once(self, song):
        """Play the melody once. Stops at once when the song is switched off."""
        for frequency_hz, beats in song:
            self._sound(True, frequency_hz)
            playing = self._song_wait(song, beats * BEAT_S * 0.85)
            self._sound(False)
            if not playing or not self._song_wait(song, beats * BEAT_S * 0.15):
                return   # short gap between notes above
        self._song_wait(song, _SONG_PAUSE_S)

    def _run(self):
        while not self._stop.is_set():
            song = self._song
            if song is not None:
                self._play_song_once(song)
                continue
            interval = self._interval
            if interval is None:
                self._sound(False)
                self._stop.wait(_POLL_S)
                continue
            if interval == 0:
                self._sound(True)
                self._stop.wait(_POLL_S)
                continue

            # One beep, then a pause. The pause ends early if the obstacle
            # comes closer, so the rhythm reacts at once.
            started = time.monotonic()
            self._sound(True)
            self._stop.wait(config.BEEP_LENGTH_S)
            self._sound(False)
            while not self._stop.is_set():
                interval = self._interval
                if not interval or self._song or time.monotonic() - started >= interval:
                    break
                self._stop.wait(_POLL_S)
