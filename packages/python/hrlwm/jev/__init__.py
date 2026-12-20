"""The reading layer: a decision-model client with a request cache, local option lists, a span contract and a
2-of-3 vote. See governances/docs/reading-layer.md.

The model reads one sentence at a time and only chooses among short, local options that code builds from the world
(mentions of people, places, objects found in the sentence or the preceding sentences). Every answer is kept only if
the words it points at are in the sentence, and only if enough independent readings agree. Everything the model was
asked and answered is cached by the sha256 of the exact request body, so `replay` rebuilds the claims with no network.
"""
from .client import Client, CostCapExceeded, body_key
from .config import JevConfig, load_config
from .read import read_sentences, replay

__all__ = ["Client", "CostCapExceeded", "body_key", "JevConfig", "load_config", "read_sentences", "replay"]
