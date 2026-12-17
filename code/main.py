"""Parking distance indicator: three sensors, three LEDs, a buzzer and MQTT.

The rear sensor controls the LEDs. The buzzer warns about the closest obstacle
in any of the three directions (rear, left, right). All distances are also sent
to the dashboard, which shows whether the car is parked.

Run:             python3 main.py
Without a Pi:    python3 main.py --simulate
Without MQTT:    python3 main.py --offline
Stop:            Ctrl+C
"""
import itertools
import sys
import time

import config
import hardware
import leds
import parking
import sensor
import settings
from buzzer import Buzzer


def connect_mqtt(buzzer):
    """Start the MQTT link, or return None if it is switched off or not installed."""
    if "--offline" in sys.argv:
        return None
    try:
        from mqtt_link import MqttLink
    except ImportError as error:
        print(f"Running without MQTT: {error} (see README.md).")
        return None

    def on_settings(data):
        try:
            checked = settings.validate(data)
        except ValueError as error:
            print(f"MQTT: ignoring settings: {error}")
            return
        settings.apply(checked, buzzer)
        print(f"MQTT: new settings {checked}")

    return MqttLink(on_settings)


def measure(smoothers, names):
    """Ping the sensors one after the other, so their echoes do not interfere."""
    for name in names:
        smoothers[name].add(sensor.read_once(name))
        time.sleep(config.PAUSE_BETWEEN_PINGS_S)


def text(distance_cm):
    return "   -    " if distance_cm is None else f"{distance_cm:5.1f} cm"


def main(leds_follow_closest=False):
    """Run the indicator. With leds_follow_closest=True the LEDs show the closest
    obstacle of all three sensors instead of only the rear one (see main_all.py)."""
    hardware.setup()
    buzzer = Buzzer()
    link = connect_mqtt(buzzer)
    smoothers = {name: sensor.Smoother() for name in config.SENSORS}
    next_side = itertools.cycle(("left", "right"))
    try:
        while True:
            # The rear sensor is read in every round, the side sensors take turns,
            # so the LEDs and the buzzer still react quickly.
            measure(smoothers, ("rear", next(next_side)))
            distances = {name: smoother.value() for name, smoother in smoothers.items()}

            rear = distances["rear"]
            closest = min((d for d in distances.values() if d is not None), default=None)

            # The LEDs show the rear distance, or the closest obstacle in main_all.py.
            level = leds.warning_level(closest if leds_follow_closest else rear)
            leds.show(level)

            # The buzzer beeps for the closest obstacle, whichever side it is on.
            buzzer.update(closest, leds.warning_level(closest))

            state = parking.check(rear, distances["left"], distances["right"])
            if link is not None:
                link.publish_status(distances, level, {**state, **parking.limits()},
                                    settings.current(buzzer.enabled))

            parked = "PARKED" if state["parked"] else ""
            print(f"rear {text(rear)}  left {text(distances['left'])}  "
                  f"right {text(distances['right'])}  {level or '-':6} {parked:6} "
                  f"{' '.join(state['hints'])}")
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        if link is not None:
            link.close()
        buzzer.close()
        hardware.cleanup()


if __name__ == "__main__":
    main()
