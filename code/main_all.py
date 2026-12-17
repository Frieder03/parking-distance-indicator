"""Like main.py, but the LEDs warn about all three sensors.

In main.py the LEDs only show the rear sensor. Here they show the closest
obstacle on any side (rear, left or right), just like the buzzer. Everything
else is the same: buzzer, parking check, MQTT and dashboard.

Run:             python3 main_all.py
Without a Pi:    python3 main_all.py --simulate
Without MQTT:    python3 main_all.py --offline
Stop:            Ctrl+C
"""
import main

if __name__ == "__main__":
    main.main(leds_follow_closest=True)
