"""The closed reason-code table, `reasons.tsv`, next to this file."""
import csv
from dataclasses import dataclass
from pathlib import Path

PATH = Path(__file__).with_name("reasons.tsv")
COLUMNS = ["code", "family", "stage", "definition", "example"]


@dataclass(frozen=True)
class Reason:
    code: str
    family: str
    stage: str
    definition: str
    example: str


def load_reasons(path=PATH):
    with open(path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        if reader.fieldnames != COLUMNS:
            raise ValueError(f"{path}: header must be {COLUMNS}, got {reader.fieldnames}")
        rows = [Reason(**row) for row in reader]
    codes = [r.code for r in rows]
    if len(codes) != len(set(codes)):
        raise ValueError(f"{path}: duplicate reason code")
    return {r.code: r for r in rows}


REASONS = load_reasons()


def reason_codes(stage=None):
    return [c for c, r in REASONS.items() if stage is None or r.stage == stage]


def family_of(code):
    """Family is a total function of the code; an unknown code is an error, not a default."""
    return REASONS[code].family
