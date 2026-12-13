"""A minimal trainable baseline for scalar, evenly or unevenly spaced series."""
from . import _native
import math
from statistics import mean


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


class Drift:
    def __init__(self, data):
        self._data = bytes(data)
        self.last, _ = _native.predict(self._data, [])

    @classmethod
    def fit(cls, rows):
        return cls(_native.train(_series(rows, 2)))

    @classmethod
    def loads(cls, data):
        return cls(data)

    def dumps(self):
        return self._data

    def predict_many(self, ticks):
        ticks = list(ticks)
        if any(type(t) is not int for t in ticks):
            raise ValueError("expected integer ticks")
        return _native.predict(self._data, ticks)[1]

    def predict(self, tick):
        return self.predict_many([tick])[0]


def evaluate(model, rows):
    data = _series(rows, 1)
    predictions = model.predict_many(t for t, _ in data)
    result = dict(n=len(data), mae=mean(abs(x-y) for x, (_, y) in zip(predictions, data)),
                  persistence_mae=mean(abs(model.last-y) for _, y in data))
    if not all(math.isfinite(v) for v in result.values()):
        raise ValueError("nonfinite score")
    return result
