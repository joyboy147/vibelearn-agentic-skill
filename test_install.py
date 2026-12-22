"""Exercise the real installer against disposable user directories."""
import os
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
from unittest import TestCase, mock

import install


class Installation(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.source = root / "source"
        self.target = root / ".agents/skills/learning-mode"
        self.rules = root / ".codex/AGENTS.md"
        self.rules.parent.mkdir()
        self.original = b"Existing instructions without trailing newline"
        self.rules.write_bytes(self.original)
        copytree(install.SOURCE / "learning-mode", self.source / "learning-mode")
        self.block = (install.SOURCE / "global-instructions.md").read_bytes()
        (self.source / "global-instructions.md").write_bytes(self.block)
        for patch in (mock.patch.object(install, "SOURCE", self.source),
                      mock.patch.dict(os.environ, HOME=str(root), CODEX_HOME=str(self.rules.parent))):
            patch.start()
            self.addCleanup(patch.stop)

    def retry(self):
        self.assertFalse(self.target.exists())
        self.assertEqual(self.rules.read_bytes(), self.original)
        install.install()
        expected = self.original + b"\n\n" + self.block
        self.assertEqual(self.rules.read_bytes(), expected)
        for name in ("SKILL.md", "agents/openai.yaml"):
            self.assertEqual((self.target / name).read_bytes(),
                             (self.source / "learning-mode" / name).read_bytes())
        backups = list(self.rules.parent.glob("AGENTS.md.bak.*"))
        self.assertTrue(backups)
        for path in backups:
            self.assertEqual(path.read_bytes(), self.original)
        with self.assertRaises(SystemExit):
            install.install()
        self.assertEqual(self.rules.read_bytes(), expected)

    def test_missing_policy(self):
        policy = self.source / "learning-mode/agents/openai.yaml"
        content = policy.read_bytes()
        policy.unlink()
        with self.assertRaises(FileNotFoundError):
            install.install()
        policy.write_bytes(content)
        self.retry()

    def test_failed_publish(self):
        with mock.patch.object(Path, "replace", side_effect=PermissionError):
            with self.assertRaises(PermissionError):
                install.install()
        self.retry()

    def test_override(self):
        (self.rules.parent / "AGENTS.override.md").write_text("Override")
        with self.assertRaises(SystemExit):
            install.install()
        self.assertFalse(self.target.exists())
        self.assertEqual(self.rules.read_bytes(), self.original)

    def test_new_home(self):
        self.rules.unlink()
        install.install()
        self.assertEqual(self.rules.read_bytes(), self.block)
        self.assertFalse(list(self.rules.parent.glob("AGENTS.md.bak.*")))
        self.assertTrue((self.target / "SKILL.md").is_file())
