"""A minimal trainable baseline for scalar, evenly or unevenly spaced series."""
from . import _native
from .data import _series
from .metrics import evaluate as evaluate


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
