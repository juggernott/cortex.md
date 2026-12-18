import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import cortex
import init_hq
import test_cortex


class Starter(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name) / "brain"

    def test_offline(self):
        with patch("subprocess.run", side_effect=AssertionError):
            root = init_hq.create(self.folder)
        for client in ("CLAUDE", "GEMINI"):
            self.assertIn("AGENTS.md", (root / f"{client}.md").read_text())
        guide = (root / "AGENTS.md").read_text()
        files = list((root / "topics").glob("*.md"))
        self.assertEqual(len(files), 4)
        for topic in files:
            self.assertIn(topic.name, guide)
            if topic.stem != "project-launch":
                self.assertNotIn("Tuesday", topic.read_text())

    def test_no_overwrite(self):
        self.folder.mkdir()
        original = self.folder / "AGENTS.md"
        original.write_text("existing guide")
        with self.assertRaises(FileExistsError):
            init_hq.create(self.folder)
        self.assertEqual(original.read_text(), "existing guide")
        self.assertEqual(list(self.folder.iterdir()), [original])

    def test_outside_toolkit(self):
        with self.assertRaises(ValueError):
            init_hq.create(Path(__file__).parent / "brain")

    def test_handoff(self):
        repo = test_cortex.Handoff()
        self.addCleanup(repo.doCleanups)
        repo.setUp()
        topics = init_hq.create(self.folder) / "topics"
        for path in topics.glob("*.md"):
            cortex.save(repo.root, path.stem, "new", path.read_text(), "starter")
        key = "project-launch"
        version = cortex.read(repo.root, key)[1]
        note = (topics / f"{key}.md").read_text()
        cortex.save(repo.root, key, version, note.replace("Tuesday", "Friday"), "edit")
        with self.assertRaises(ValueError):
            cortex.save(repo.root, key, version, note, "stale")
        body = cortex.read(repo.root, key)[2]
        self.assertIn("Friday", body)
        self.assertNotIn("Tuesday", body)
        self.assertIn("unconfirmed", body)
