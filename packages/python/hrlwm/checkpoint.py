"""Journal checkpoint schema and JSON interchange."""
from dataclasses import asdict, dataclass
import json

SCHEMA = 1


def _text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("nonblank text required")
    return value


def _nat(n):
    if type(n) is not int or n < 0:
        raise ValueError("expected a nonnegative integer")
    return n


@dataclass(frozen=True)
class Checkpoint:
    branch: str
    seq: int
    digest: str
    schema: int = SCHEMA

    def __post_init__(self):
        _text(self.branch)
        _nat(self.seq)
        if _nat(self.schema) != SCHEMA or len(_text(self.digest)) != 64:
            raise ValueError("unsupported or malformed checkpoint")

    def dumps(self):
        return json.dumps(asdict(self), sort_keys=True)

    @classmethod
    def loads(cls, text):
        obj = json.loads(text)
        if not isinstance(obj, dict) or set(obj) != {"branch", "seq", "digest", "schema"}:
            raise ValueError("malformed checkpoint")
        return cls(**obj)
