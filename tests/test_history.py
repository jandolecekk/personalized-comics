import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/personalized-comics/scripts/history.py"


class RevisionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "book"
        self.root.mkdir()
        (self.root / "book.json").write_text("{}")
        self.history = self.root / ".history"

    def run_cli(self, command, *args, fail=False):
        result = subprocess.run([sys.executable, SCRIPT, command, self.root, *args],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 2 if fail else 0, result.stderr)
        return result.stdout.strip()

    @unittest.skipIf(sys.platform == "win32", "Colon is reserved on Windows")
    def test_unrestorable_filename(self):
        (self.root / "refs").mkdir()
        (self.root / "refs/photo 10:30.png").touch()
        self.run_cli("save", fail=True)
        self.assertEqual(self.run_cli("list"), "")

    def test_roundtrip(self):
        self.assertEqual(self.run_cli("list"), "")
        for name in ("art/001.png", "profiles/keeper.json", "refs/cast/front.png", "exports/1/digital.pdf"):
            path = self.root / name
            path.parent.mkdir(parents=True)
            path.write_bytes(name.encode())
        revision = self.run_cli("save", "--label", "Ending")
        (self.root / "book.json").write_text('{"title":"Another ending"}')
        self.run_cli("save")
        self.assertEqual(len(list((self.history / "objects").iterdir())), 5)
        self.assertIn(revision + ' "Ending"', self.run_cli("list"))
        restored = Path(self.run_cli("restore", revision))
        self.assertEqual((restored / "book.json").read_text(), "{}")
        self.assertIn("Another ending", (self.root / "book.json").read_text())
        self.assertTrue((restored / "prompts").is_dir())
        self.assertFalse((restored / "exports").exists())
        self.assertEqual((restored / ".gitignore").read_text(), "*\n")
        for name in ("art/001.png", "profiles/keeper.json", "refs/cast/front.png"):
            self.assertEqual((restored / name).read_bytes(), name.encode())

    def test_corruption_and_escape(self):
        revision = self.run_cli("save")
        manifest = self.history / (revision + ".json")
        data = json.loads(manifest.read_text())
        key = data["files"]["book.json"]
        data["files"]["art/../../escaped"] = key
        manifest.write_text(json.dumps(data))
        self.run_cli("restore", revision, fail=True)
        del data["files"]["art/../../escaped"]
        manifest.write_text(json.dumps(data))
        (self.history / "objects" / key).write_bytes(b"damage")
        self.run_cli("restore", revision, fail=True)
        self.run_cli("save", fail=True)
        self.assertEqual(list(self.root.parent.iterdir()), [self.root])

    def test_symlinks(self):
        (self.root / "refs").symlink_to(self.root.parent, target_is_directory=True)
        self.run_cli("save", fail=True)
        self.assertEqual(self.run_cli("list"), "")
