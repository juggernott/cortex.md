"""Two independent readers using the same simulated GitHub Contents API."""

import base64
import hashlib
import unittest
from unittest.mock import patch

import cortex


class Handoff(unittest.TestCase):
    def setUp(self):
        self.files = {}
        self.info = {"visibility": "private", "fork": False, "full_name": "demo/brain"}
        mock = patch("cortex.api", side_effect=self.api)
        mock.start()
        self.addCleanup(mock.stop)
        self.root = cortex.connect("demo/brain")

    def api(self, path, data=None):
        if path == "repos/demo/brain":
            return self.info
        current = self.files.get(path)
        if data is None:
            return current
        if data.get("sha") != (current or {}).get("sha"):
            raise RuntimeError("409 conflict")
        raw = base64.b64decode(data["content"])
        obj = {
            "type": "file",
            "sha": hashlib.sha256(raw).hexdigest(),
            "size": len(raw),
            "content": data["content"],
            "encoding": "base64",
        }
        self.files[path] = obj
        return {"content": obj, "commit": {"html_url": "demo/commit/" + obj["sha"]}}

    def test_two_assistants(self):
        cortex.save(self.root, "launch", "new", "Tuesday", "owner")
        a = cortex.read(self.root, "launch")[1]
        b = cortex.read(self.root, "launch")[1]
        cortex.save(self.root, "launch", a, "Friday", "correction")
        with self.assertRaisesRegex(ValueError, "changed"):
            cortex.save(self.root, "launch", b, "Tuesday", "stale")
        latest = cortex.read(self.root, "launch")[2]
        self.assertIn("Friday", latest)
        self.assertNotIn("Tuesday", latest)

    def test_private_nonfork(self):
        for visibility, fork in [
            ("public", False),
            ("internal", False),
            ("private", True),
        ]:
            self.info.update(visibility=visibility, fork=fork)
            with self.assertRaises(ValueError):
                cortex.connect("demo/brain")

    def test_topics(self):
        for bad in ["../secret", "/test", "a?ref=old", "notes/file", ""]:
            with self.assertRaises(ValueError):
                cortex.read(self.root, bad)

    def test_refuse_blank_or_oversize(self):
        for note in [" ", "x" * 16384]:
            with self.assertRaises(ValueError):
                cortex.save(self.root, "launch", "new", note, "demo")
        self.assertEqual({}, self.files)

    def test_oversized_unicode_edit_keeps_note(self):
        cortex.save(self.root, "plan", "new", "周五 🚀", "demo")
        _, version, body = cortex.read(self.root, "plan")
        self.assertTrue(body.endswith("\n\n周五 🚀\n"), body)
        note = "星" * 5500
        self.assertLess(len(note), 16384)
        self.assertGreater(len(note.encode()), 16384)
        with self.assertRaisesRegex(ValueError, "Split long notes"):
            cortex.save(self.root, "plan", version, note, "demo")
        self.assertEqual((version, body), cortex.read(self.root, "plan")[1:])

    def test_create_collision(self):
        cortex.save(self.root, "plan", "new", "Plan A", "demo")
        with self.assertRaises(ValueError):
            cortex.save(self.root, "plan", "new", "Plan B", "demo")

    def test_concurrent_edit_after_read(self):
        cortex.save(self.root, "plan", "new", "Plan A", "demo")
        path, version, _ = cortex.read(self.root, "plan")

        def race(p, data=None):
            if data:
                self.files[path]["sha"] = "changed"
            return self.api(p, data)

        with (
            patch("cortex.api", side_effect=race),
            self.assertRaisesRegex(RuntimeError, "409"),
        ):
            cortex.save(self.root, "plan", version, "Plan B", "demo")

    def test_unverified_write(self):
        with (
            patch("cortex.read", return_value=("target", "new", "")),
            self.assertRaisesRegex(RuntimeError, "differs"),
        ):
            cortex.save(self.root, "test", "new", "hello", "demo")
