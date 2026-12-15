import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path

from chasegit.commands.save import collect_files, next_id

REPO = Path(__file__).resolve().parents[1]


def run_chase(cwd: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [str(REPO / "chase"), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
    )


class TestNextId(unittest.TestCase):
    def test_empty_snapshots_returns_one(self):
        with tempfile.TemporaryDirectory() as td:
            self.assertEqual(next_id(Path(td)), 1)

    def test_numeric_max_survives_two_digit_ids(self):
        with tempfile.TemporaryDirectory() as td:
            snapshots = Path(td)
            for i in range(1, 11):
                (snapshots / str(i)).mkdir()
            self.assertEqual(next_id(snapshots), 11)

    def test_non_numeric_entries_are_ignored(self):
        with tempfile.TemporaryDirectory() as td:
            snapshots = Path(td)
            (snapshots / "1").mkdir()
            (snapshots / "notes").mkdir()
            self.assertEqual(next_id(snapshots), 2)


class TestCollectFiles(unittest.TestCase):
    def test_only_regular_files_sorted_relative(self):
        with tempfile.TemporaryDirectory() as td:
            files_dir = Path(td)
            (files_dir / "a.txt").write_text("hello", encoding="utf-8")
            (files_dir / "sub").mkdir()
            (files_dir / "sub" / "b.txt").write_text("world", encoding="utf-8")
            self.assertEqual(collect_files(files_dir), ["a.txt", "sub/b.txt"])


class TestSave(unittest.TestCase):
    def test_save_creates_snapshot(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "a.txt").write_text("hello", encoding="utf-8")
            (root / "sub").mkdir()
            (root / "sub" / "b.txt").write_text("world", encoding="utf-8")

            result = run_chase(root, "save", "-m", "first")

            self.assertEqual(result.returncode, 0, result.stderr)
            snapshot = root / ".chase" / "snapshots" / "1"
            self.assertTrue((snapshot / "files" / "a.txt").is_file())
            self.assertTrue((snapshot / "files" / "sub" / "b.txt").is_file())
            self.assertNotIn(
                ".chase", [p.name for p in (snapshot / "files").iterdir()]
            )

            meta = json.loads((snapshot / "meta.json").read_text(encoding="utf-8"))
            self.assertEqual(meta["id"], 1)
            self.assertEqual(meta["message"], "first")
            self.assertEqual(meta["files"], ["a.txt", "sub/b.txt"])
            self.assertIn("time", meta)
            self.assertIn("Saved snapshot 1 (2 files)", result.stdout)

    def test_second_save_keeps_first(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "a.txt").write_text("hello", encoding="utf-8")

            self.assertEqual(run_chase(root, "save", "-m", "first").returncode, 0)
            self.assertEqual(run_chase(root, "save", "-m", "second").returncode, 0)

            snapshots = root / ".chase" / "snapshots"
            self.assertEqual(
                sorted(p.name for p in snapshots.iterdir()), ["1", "2"]
            )
            meta2 = json.loads(
                (snapshots / "2" / "meta.json").read_text(encoding="utf-8")
            )
            self.assertEqual(meta2["id"], 2)
            self.assertEqual(meta2["message"], "second")

    def test_failure_does_not_destroy_existing(self):
        if os.geteuid() == 0:
            self.skipTest("root bypasses permission bits")
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "a.txt").write_text("hello", encoding="utf-8")
            self.assertEqual(run_chase(root, "save", "-m", "first").returncode, 0)

            locked = root / "locked.txt"
            locked.write_text("secret", encoding="utf-8")
            locked.chmod(0o000)

            result = run_chase(root, "save", "-m", "second")

            self.assertEqual(result.returncode, 1)
            self.assertIn("chase: ", result.stderr)
            snapshots = root / ".chase" / "snapshots"
            self.assertEqual([p.name for p in snapshots.iterdir()], ["1"])
            self.assertEqual(
                (snapshots / "1" / "files" / "a.txt").read_text(encoding="utf-8"),
                "hello",
            )

    def test_usage_error_returns_two(self):
        with tempfile.TemporaryDirectory() as td:
            result = run_chase(Path(td), "save", "--bad")
            self.assertEqual(result.returncode, 2)
            self.assertIn("unrecognized arguments", result.stderr)


if __name__ == "__main__":
    unittest.main()
