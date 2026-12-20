"""The world as a code of provisions (see governances/docs/world-model.md): provisions with validity, scene specs that cite them,
a Python twin of the kernel's reference check, and the generator of the Lean modules."""
from .model import Provision, load_provisions, provisions_digest
from .spec import Finding, SceneUse, check_spec, load_spec, resolve

__all__ = ["Provision", "load_provisions", "provisions_digest", "Finding", "SceneUse", "check_spec", "load_spec",
           "resolve"]
