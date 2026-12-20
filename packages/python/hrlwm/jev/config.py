"""Reading-layer configuration (JSON). The model version is pinned here and goes into every request body, so a changed
model is a different request and a different cache entry. The API key is never in the config: `key_env` names an
environment variable, or `key_file` a path to a file holding the key; it is read when a live request is made.

    endpoint          URL of the decision service
    model             the pinned model version (required; the example file holds a placeholder that is refused)
    key_env           name of the environment variable with the key, or ""
    key_file          path of a file with the key, or ""    (one of the two is needed for live calls)
    readings          how many times each group is asked (default 3)
    agree_min         readings that must pick the same option (default 2)
    choice_min_p      least probability of the chosen option in a reading (default 0.3)
    noul_true_min     least value for a yes/no answer to count as yes (default 0.5)
    p_override        {question id: choice_min_p}
    max_workers       parallel requests (default 4)
    max_tries         attempts per request on 429 and 5xx (default 6)
    price_per_mtok_in USD per million input tokens, used for the estimate (default 0)
    cost_cap_usd      stop before a live request that would take the spend above this (default 5)
    pilot_sentences   with `pilot` mode, read only this many sentences (default 20)
"""
import json
from dataclasses import dataclass, field
from pathlib import Path

PLACEHOLDER = "PIN-THE-MODEL-VERSION-HERE"


@dataclass
class JevConfig:
    endpoint: str
    model: str
    key_env: str = ""
    key_file: str = ""
    readings: int = 3
    agree_min: int = 2
    choice_min_p: float = 0.3
    noul_true_min: float = 0.5
    p_override: dict = field(default_factory=dict)
    max_workers: int = 4
    max_tries: int = 6
    price_per_mtok_in: float = 0.0
    cost_cap_usd: float = 5.0
    pilot_sentences: int = 20

    def p_for(self, question):
        return float(self.p_override.get(question, self.choice_min_p))


def load_config(path):
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    known = set(JevConfig.__dataclass_fields__)
    extra = set(raw) - known - {"note"}
    if extra:
        raise ValueError(f"{path}: unknown keys {sorted(extra)}")
    cfg = JevConfig(**{k: v for k, v in raw.items() if k in known})
    if not cfg.model or cfg.model == PLACEHOLDER:
        raise ValueError(f"{path}: `model` must name the pinned model version")
    if not cfg.endpoint:
        raise ValueError(f"{path}: `endpoint` is required")
    if not (1 <= cfg.agree_min <= cfg.readings):
        raise ValueError(f"{path}: agree_min must be between 1 and readings")
    return cfg
