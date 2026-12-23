"""Compare JSON-compatible experiment documents without mutable state."""
import json
from math import isfinite
from pathlib import Path

_MISSING = object()


def _validate(value):
    if type(value) is dict:
        if not all(isinstance(key, str) for key in value):
            raise TypeError("JSON object keys must be strings")
        for member in value.values():
            _validate(member)
    elif type(value) is list:
        for member in value:
            _validate(member)
    elif type(value) is float and not isfinite(value):
        raise ValueError("non-finite JSON numeric values")
    elif type(value) not in (str, int, float, bool, type(None)):
        raise TypeError("value must be JSON-compatible")


def _equal(a, b):
    if type(a) is not type(b):
        return False
    if isinstance(a, list):
        return len(a) == len(b) and all(_equal(x, y) for x, y in zip(a, b))
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(_equal(a[key], b[key]) for key in a)
    return a == b


def _pointer(parts):
    return "".join("/" + token.replace("~", "~0").replace("/", "~1") for token in parts)


def diff(old, new):
    """Return change dicts, sorted by object keys; arrays compared atomically."""
    _validate(old)
    _validate(new)
    changes = []

    def visit(a, b, path):
        if a is not _MISSING and b is not _MISSING and _equal(a, b):
            return
        if type(a) is dict and type(b) is dict:
            for key in sorted(a.keys() | b.keys()):
                visit(a.get(key, _MISSING), b.get(key, _MISSING), path + [key])
            return
        change = {"path": _pointer(path)}
        if a is _MISSING:
            change.update(kind="added", new=b)
        elif b is _MISSING:
            change.update(kind="removed", old=a)
        else:
            change.update(kind="changed", old=a, new=b)
            if type(a) in (int, float) and type(b) in (int, float):
                try:
                    delta = b - a
                    if type(delta) is int or isfinite(delta):
                        change["delta"] = delta
                except OverflowError:
                    pass
        changes.append(change)

    visit(old, new, [])
    return changes


def compare_files(old_path, new_path):
    """Load two UTF-8 JSON documents and compare them."""
    return diff(json.loads(Path(old_path).read_text(encoding="utf-8")),
                json.loads(Path(new_path).read_text(encoding="utf-8")))
