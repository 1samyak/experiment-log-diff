import unittest
import tempfile
from pathlib import Path
from experiment_diff import diff, compare_files


class TestExperimentDiff(unittest.TestCase):
    def test_nested_numeric(self):
        changes = diff({"model": {"f1": 0.5}}, {"model": {"f1": 0.75}})
        self.assertEqual(changes, [{"path": "/model/f1", "kind": "changed",
                                    "old": 0.5, "new": 0.75, "delta": 0.25}])

    def test_missing_versus_null(self):
        self.assertEqual(diff({}, {"x": None}), [{"path": "/x", "kind": "added", "new": None}])
        self.assertEqual(diff({"x": None}, {}), [{"path": "/x", "kind": "removed", "old": None}])

    def test_pointer_escape(self):
        result = diff({"a/b~": 2}, {"a/b~": 3})
        self.assertEqual(result[0]["path"], "/a~1b~0")

    def test_arrays_atomic_and_type_aware(self):
        changes = diff({"a": [True, 2]}, {"a": [1, 2]})
        self.assertEqual(changes[0]["path"], "/a")
        self.assertNotIn("delta", changes[0])

    def test_equal_and_order(self):
        self.assertEqual(diff({"a": 1, "b": 2}, {"b": 2, "a": 1}), [])
        paths = [x["path"] for x in diff({}, {"z": 1, "a": 2})]
        self.assertEqual(paths, ["/a", "/z"])

    def test_nonfinite(self):
        with self.assertRaises(ValueError):
            diff({}, {"x": float("nan")})

    def test_files(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "old.json"
            q = Path(d) / "new.json"
            p.write_text('{"n": 1}', encoding="utf-8")
            q.write_text('{"n": 2}', encoding="utf-8")
            self.assertEqual(compare_files(p, q)[0]["delta"], 1)


if __name__ == "__main__":
    unittest.main()
