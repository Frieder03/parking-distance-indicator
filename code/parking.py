"""Parking check from the three distances. The result is shown on the dashboard.

The car counts as parked when its rear is closer than PARKED_BELOW_CM to the
obstacle behind it. The hints say what is still wrong. A side sensor without a
reading means that nothing is in range on that side.
"""
import config


def check(rear_cm, left_cm, right_cm):
    """Return {"parked": True/False, "hints": [...]} for one set of distances.

    Possible hints: "no_rear_reading", "reverse_further", "too_close_rear",
    "too_close_left", "too_close_right".
    """
    hints = []
    if rear_cm is None:
        hints.append("no_rear_reading")
    elif rear_cm >= config.PARKED_BELOW_CM:
        hints.append("reverse_further")
    elif rear_cm < config.RED_BELOW_CM:
        hints.append("too_close_rear")

    for side, distance in (("left", left_cm), ("right", right_cm)):
        if distance is not None and distance < config.SIDE_MIN_CM:
            hints.append(f"too_close_{side}")

    parked = rear_cm is not None and rear_cm < config.PARKED_BELOW_CM
    return {"parked": parked, "hints": hints}


def limits():
    """The limits of the check, so the dashboard can draw them."""
    return {"parked_below_cm": config.PARKED_BELOW_CM, "side_min_cm": config.SIDE_MIN_CM}
