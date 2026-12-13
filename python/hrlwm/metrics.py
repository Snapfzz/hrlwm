"""Holdout metrics for scalar predictive models."""
import math
from statistics import mean

from .data import _series


def evaluate(model, rows):
    data = _series(rows, 1)
    predictions = model.predict_many(t for t, _ in data)
    result = dict(n=len(data), mae=mean(abs(x-y) for x, (_, y) in zip(predictions, data)),
                  persistence_mae=mean(abs(model.last-y) for _, y in data))
    if not all(math.isfinite(v) for v in result.values()):
        raise ValueError("nonfinite score")
    return result
