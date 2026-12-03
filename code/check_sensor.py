"""Step 2: print the readings of the sensors, without LEDs. Stop with Ctrl+C.

All sensors:    python3 check_sensor.py
Only some:      python3 check_sensor.py left right
"-" means no valid echo, e.g. nothing in range or a wiring problem.
"""
import sys
import time

import config
import hardware
import sensor


def main():
    names = [arg for arg in sys.argv[1:] if arg in config.SENSORS] or list(config.SENSORS)
    hardware.setup()
    try:
        while True:
            parts = []
            for name in names:
                distance = sensor.read_once(name)
                value = "    -   " if distance is None else f"{distance:5.1f} cm"
                parts.append(f"{name} {value}")
                time.sleep(config.PAUSE_BETWEEN_PINGS_S)
            print("   ".join(parts))
            time.sleep(0.3)
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        hardware.cleanup()


if __name__ == "__main__":
    main()
