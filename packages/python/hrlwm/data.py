"""Observation validation shared by training and scoring."""
import math


def _series(rows, minimum):
    data = list(rows)
    if len(data) < minimum:
        raise ValueError("insufficient observations")
    if any(type(t) is not int or type(x) not in (int, float) or not math.isfinite(x)
           for t, x in data):
        raise ValueError("expected integer ticks and finite values")
    if any(a[0] >= b[0] for a, b in zip(data, data[1:])):
        raise ValueError("ticks must increase")
    return data
