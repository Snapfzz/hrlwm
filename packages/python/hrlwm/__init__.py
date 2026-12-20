"""HRLWM public surface.

The world SDK (`World`, `Checkpoint`, `Drift`, ...) needs the compiled `_native` module and is loaded on first use.
The pipeline packages (`hrlwm.schema`, `hrlwm.pack`, `hrlwm.bind`, `hrlwm.bench`) are pure Python and import without it,
so the pack tools in `packages/tools/historical` can use them from a checkout.
"""
_LAZY = {
    "World": ".core", "Checkpoint": ".core",
    "simulate": ".runtime", "compare": ".runtime",
    "Drift": ".learning",
    "evaluate": ".metrics",
    "__version__": "._native",
}
__all__ = ["World", "Checkpoint", "Drift", "evaluate", "simulate", "compare"]


def __getattr__(name):
    target = _LAZY.get(name)
    if target is None:
        raise AttributeError(f"module 'hrlwm' has no attribute {name!r}")
    import importlib
    module = importlib.import_module(target, __name__)
    attr = "VERSION" if name == "__version__" else name
    value = getattr(module, attr)
    globals()[name] = value
    return value
