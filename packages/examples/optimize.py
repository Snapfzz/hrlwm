"""Select a training window using past-only rolling validation."""
from hrlwm import Drift, evaluate

data = list(enumerate([1, 4, 6, 8, 10, 11, 12, 13, 15, 16]))
dev, holdout = data[:-2], data[-2:]


def loss(window):
    return sum(evaluate(Drift.fit(dev[i-window:i]), [dev[i]])["mae"]
               for i in range(4, len(dev))) / (len(dev) - 4)


if __name__ == "__main__":
    best = min([2, 3, 4], key=loss)
    model = Drift.fit(dev[-best:])
    print(dict(window=best, validation_mae=loss(best), test=evaluate(model, holdout)))
