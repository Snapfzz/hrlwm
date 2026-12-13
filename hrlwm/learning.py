"""A minimal trainable baseline for scalar, evenly or unevenly spaced series."""
import json
import math
from dataclasses import dataclass, asdict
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


@dataclass(frozen=True)
class Drift:
    cutoff: int
    last: float
    rate: float

    def __post_init__(self):
        _series([(self.cutoff, self.last), (self.cutoff+1, self.rate)], 2)

    @classmethod
    def fit(cls, rows):
        data = _series(rows, 2)
        rates = [(y-x)/(u-t) for (t,x),(u,y) in zip(data, data[1:])]
        return cls(*data[-1], mean(rates))

    def predict(self, tick):
        if type(tick) is not int or tick <= self.cutoff:
            raise ValueError("prediction must follow the training cutoff")
        value = self.last + (tick-self.cutoff)*self.rate
        if not math.isfinite(value):
            raise ValueError("nonfinite prediction")
        return value

    def dumps(self):
        return json.dumps({"format": "drift/1", **asdict(self)}, sort_keys=True)

    @classmethod
    def loads(cls, text):
        obj = json.loads(text)
        if obj.pop("format", None) != "drift/1":
            raise ValueError("unknown model format")
        return cls(**obj)


def evaluate(model, rows):
    data = _series(rows, 1)
    result = dict(n=len(data), mae=mean(abs(model.predict(t)-y) for t,y in data),
                  persistence_mae=mean(abs(model.last-y) for _,y in data))
    if not all(math.isfinite(v) for v in result.values()):
        raise ValueError("nonfinite score")
    return result
