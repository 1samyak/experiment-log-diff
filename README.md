# Experiment log diff

Compare two JSON experiment records to see what actually changed between runs. The library walks structured keys in deterministic order, reports additions/removals, and adds numeric deltas when both values are finite number types.

```python
from experiment_diff import diff

before = {"seed": 11, "metrics": {"accuracy": 0.7}}
after = {"seed": 11, "metrics": {"accuracy": 0.8}, "note": "demo"}
for change in diff(before, after):
    print(change["path"], change["kind"])
```

```text
/metrics/accuracy changed
/note added
```

The first record carries the original metric values and the new-minus-old delta (approximately 0.1); the second reports the new note. Use `compare_files(old_path, new_path)` to load two UTF-8 JSON documents directly.

Paths are JSON Pointers. Arrays and replaced subtrees are atomic, and types are distinguished (boolean True is not numeric 1). Logs are read into memory; extremely deep objects may exceed the recursion limit. A finite numeric delta does not establish significance, fairness or real improvement.

**Privacy:** original changed values appear in the output. Redact secrets and personal information before comparing logs or sharing the result.

Python 3.10+, no extra dependencies. Run `python -m unittest -v`. MIT.
