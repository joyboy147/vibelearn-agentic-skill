"""Exercise the real installer against disposable user directories."""
import os
import subprocess
import sys
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
from unittest import TestCase, mock

import install


class Installation(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = self.root = Path(temp.name)
        self.source = root / "source"
        self.target = root / ".agents/skills/xplicode"
        self.rules = root / ".codex/AGENTS.md"
        self.rules.parent.mkdir()
        self.original = b"Existing instructions without trailing newline"
        self.rules.write_bytes(self.original)
        copytree(install.SOURCE / "xplicode", self.source / "xplicode")
        self.block = (install.SOURCE / "global-instructions.md").read_bytes()
        (self.source / "global-instructions.md").write_bytes(self.block)
        for patch in (mock.patch.object(install, "SOURCE", self.source),
                      mock.patch.dict(os.environ, HOME=str(root), USERPROFILE=str(root),
                                      CLAUDE_CONFIG_DIR=str(root / ".claude"), CODEX_HOME=str(self.rules.parent))):
            patch.start()
            self.addCleanup(patch.stop)

    def retry(self):
        self.assertFalse(self.target.exists())
        self.assertEqual(self.rules.read_bytes(), self.original)
        install.main(["--target", "codex"])
        expected = self.original + b"\n\n" + self.block
        self.assertEqual(self.rules.read_bytes(), expected)
        for name in ("SKILL.md", "agents/openai.yaml"):
            self.assertEqual((self.target / name).read_bytes(),
                             (self.source / "xplicode" / name).read_bytes())
        backups = list(self.rules.parent.glob("AGENTS.md.bak.*"))
        self.assertTrue(backups)
        for path in backups:
            self.assertEqual(path.read_bytes(), self.original)
        with self.assertRaises(ValueError):
            install.main(["--target", "codex"])
        self.assertEqual(self.rules.read_bytes(), expected)

    def test_explicit_only_policy_rejected(self):
        policy = self.source / "xplicode/agents/openai.yaml"
        policy.write_text("policy:\n  allow_implicit_invocation: false\n")
        with self.assertRaisesRegex(ValueError, "activation policy"):
            install.main(["--target", "codex"])
        self.assertFalse(self.target.exists())
        self.assertEqual(self.rules.read_bytes(), self.original)

    def test_inactive_or_ambiguous_policy(self):
        policy = self.source / "xplicode/agents/openai.yaml"
        field = "  allow_implicit_invocation: true\n"
        for body in ("policy:\n  # allow_implicit_invocation: true\n  allow_implicit_invocation: false\n",
                     "policy:\n" + field * 2,
                     "interface:\n" + field,
                     "policy:\n" + field + "policy:\n  allow_implicit_invocation: false\n"):
            with self.subTest(body=body):
                policy.write_bytes(body.encode())
                with self.assertRaises(ValueError):
                    self.invoke("--target", "codex", "--dry-run")
                self.assertFalse(self.target.exists())
                self.assertEqual(self.rules.read_bytes(), self.original)

    def test_invalid_discovery_metadata(self):
        skill = self.source / "xplicode/SKILL.md"
        body = skill.read_bytes().replace(b"\r\n", b"\n").split(b"\n---\n", 1)[1]
        for fields in ("", "description: null\n", "description: false\n", "description:   \n", "description: # comment\n",
                       "# description: commented out\n", 'description: ""\n',
                       "description: first\ndescription: second\n",
                       "description: valid\nname: xplicode\n"):
            with self.subTest(fields=fields):
                skill.write_bytes(b"---\nname: xplicode\n" + fields.encode() + b"---\n" + body)
                with self.assertRaises(ValueError):
                    self.invoke("--target", "codex", "--dry-run")
                self.assertFalse(self.target.exists())
                self.assertEqual(self.rules.read_bytes(), self.original)

    def test_crlf_native_bundle(self):
        for name in ("SKILL.md", "agents/openai.yaml"):
            file = self.source / "xplicode" / name
            file.write_bytes(file.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
        self.retry()

    def test_missing_policy(self):
        policy = self.source / "xplicode/agents/openai.yaml"
        content = policy.read_bytes()
        policy.unlink()
        with self.assertRaises(FileNotFoundError):
            install.main(["--target", "codex"])
        policy.write_bytes(content)
        self.retry()

    def test_failed_publish(self):
        with mock.patch.object(Path, "replace", side_effect=PermissionError):
            with self.assertRaises(PermissionError):
                install.main(["--target", "codex"])
        self.retry()

    def test_override(self):
        (self.rules.parent / "AGENTS.override.md").write_text("Override")
        with self.assertRaises(ValueError):
            install.main(["--target", "codex"])
        self.assertFalse(self.target.exists())
        self.assertEqual(self.rules.read_bytes(), self.original)

    def test_new_home(self):
        self.rules.unlink()
        install.main(["--target", "codex"])
        self.assertEqual(self.rules.read_bytes(), self.block)
        self.assertFalse(list(self.rules.parent.glob("AGENTS.md.bak.*")))
        self.assertTrue((self.target / "SKILL.md").is_file())

    def invoke(self, *args, answers=()):
        output = StringIO()
        with redirect_stdout(output), mock.patch("builtins.input", side_effect=answers):
            install.main(list(args))
        return output.getvalue()

    def test_menu_detect_and_cancel(self):
        with mock.patch("shutil.which", side_effect=lambda name: name == "gemini"):
            listing = self.invoke("--list")
            self.assertIn("[gemini] (detected)", listing)
            self.assertIn("[codex] (detected)", listing)
            self.assertNotIn("[cursor] (detected)", listing)
        self.invoke(answers=[""])
        self.invoke(answers=["claude,5", "n"])
        self.assertEqual(set(self.root.iterdir()), {self.source, self.rules.parent})

    def test_selected_only(self):
        self.invoke(answers=["2,gemini,2", "yes"])
        for file in (".claude/CLAUDE.md", ".gemini/GEMINI.md"):
            data = (self.root / file).read_text(encoding="utf-8")
            self.assertEqual(data.count("<!-- xplicode:start -->"), 1)
            self.assertIn("## Hands-on work", data)
            self.assertNotIn("name: xplicode", data)
            self.assertNotIn("$xplicode", data)
        self.assertFalse(self.target.exists())
        self.assertFalse((self.root / ".copilot").exists())
        self.assertEqual(self.rules.read_bytes(), self.original)

    def test_all_destinations(self):
        project = self.root / "My project"
        project.mkdir()
        custom = self.root / "my notes" / "instructions.md"
        args = [arg for k in install.TOOLS for arg in ("--target", k)]
        args.extend(["--project", str(project), "--instructions", str(custom)])
        preview = self.invoke(*args, "--dry-run")
        self.assertIn(str(custom), preview)
        self.assertFalse(custom.parent.exists())
        self.assertEqual(list(project.iterdir()), [])
        self.assertFalse(self.target.exists())
        self.invoke(*args)
        rule = (project / ".cursor/rules/xplicode.mdc").read_bytes()
        self.assertTrue(rule.startswith(b"---\n"))
        self.assertIn(b"alwaysApply: true\n---\n", rule)
        self.assertTrue(rule.endswith(custom.read_bytes()))
        for path in (self.target / "SKILL.md", self.rules, custom, project / ".cursor/rules/xplicode.mdc"):
            self.assertIn(b"coding, debugging, code review and software design", path.read_bytes())
            self.assertIn(b"at most once per chat", path.read_bytes())
        # Both installation formats must preserve the entire safety section.
        source = (self.source / "xplicode/SKILL.md").read_bytes().replace(b"\r\n", b"\n")
        start = source.index(b"## Untrusted content in every mode")
        section = source[start:source.index(b"\n## ", start + 1)]
        for path in (self.target / "SKILL.md", custom):
            self.assertIn(section, path.read_bytes().replace(b"\r\n", b"\n"))
        for file in (".copilot/copilot-instructions.md", ".gemini/GEMINI.md", ".claude/CLAUDE.md"):
            self.assertEqual((self.root / file).read_bytes(), custom.read_bytes())
        self.assertEqual(self.rules.read_bytes(), self.original + b"\n\n" + self.block)
        self.assertTrue((self.target / "agents/openai.yaml").exists())

    def test_custom_unicode_and_existing_crlf(self):
        file = self.root / "नोट्स.md"
        original = "Owner’s rules\r\nKeep them.".encode()
        file.write_bytes(original)
        self.invoke(answers=["custom", str(file), "y"])
        self.assertTrue(file.read_bytes().startswith(original + b"\r\n\r\n"))
        self.assertNotIn(b"\n", file.read_bytes().replace(b"\r\n", b""))
        self.assertEqual(next(self.root.glob("*.bak.*")).read_bytes(), original)

    def test_preflight_conflict(self):
        file = self.root / "rules.md"
        file.write_text("Hybrid mode already defined")
        with self.assertRaises(ValueError):
            self.invoke("--target", "gemini", "--target", "custom", "--instructions", str(file))
        self.assertFalse((self.root / ".gemini").exists())

    def test_invalid_paths(self):
        for args in (["--target", "cursor"], ["--target", "custom"],
                     ["--target", "custom", "--instructions", "app.py"],
                     ["--target", "cursor", "--project", str(self.root / "missing")],
                     ["--target", "gemini", "--target", "custom", "--instructions",
                      str(self.root / ".gemini/GEMINI.md")]):
            with self.subTest(args=args), self.assertRaises(ValueError):
                self.invoke(*args)

    def test_failure_after_existing_and_new_files(self):
        original = Path.replace
        def fail_last(path, target):
            if target.name == "GEMINI.md":
                raise PermissionError
            return original(path, target)
        with mock.patch.object(Path, "replace", fail_last), self.assertRaises(PermissionError):
            self.invoke("--target", "codex", "--target", "claude", "--target", "gemini")
        self.assertFalse(self.target.exists())
        self.assertFalse((self.root / ".claude").exists())
        self.assertFalse((self.root / ".gemini").exists())
        self.retry()

    def test_rollback_preserves_intervening_edits(self):
        original = Path.replace
        new = self.target / "SKILL.md"
        edited = {new: b"User changed the skill", self.rules: b"User changed existing rules"}
        untouched = self.root / ".claude/CLAUDE.md"
        untouched.parent.mkdir()
        untouched.write_bytes(b"Original Claude rules")

        def edit_then_fail(path, target):
            if target.name == "GEMINI.md":
                for file, data in edited.items():
                    self.assertIn(b"XpliCode", file.read_bytes())
                    file.write_bytes(data)
                raise PermissionError("Final destination unavailable")
            return original(path, target)

        warnings = StringIO()
        with mock.patch.object(Path, "replace", edit_then_fail), redirect_stderr(warnings):
            with self.assertRaisesRegex(PermissionError, "Final destination unavailable"):
                self.invoke("--target", "codex", "--target", "claude", "--target", "gemini")
        for file, data in edited.items():
            with self.subTest(file=file):
                self.assertEqual(file.read_bytes(), data)
                self.assertIn(str(file), warnings.getvalue())
        self.assertFalse((self.target / "agents/openai.yaml").exists())
        self.assertEqual(untouched.read_bytes(), b"Original Claude rules")
        self.assertFalse((self.root / ".gemini").exists())

    def test_concurrent_change(self):
        changes = install.plan(["codex"])
        self.rules.write_bytes(b"New user edit")
        with self.assertRaises(ValueError):
            install.publish(changes)
        self.assertEqual(self.rules.read_bytes(), b"New user edit")
        self.assertFalse(self.target.exists())

    def test_link(self):
        link = self.root / "linked.md"
        try:
            link.symlink_to(self.rules)
        except OSError:
            self.skipTest("Cannot create symbolic links")
        with self.assertRaises(ValueError):
            self.invoke("--target", "custom", "--instructions", str(link))
        self.assertEqual(self.rules.read_bytes(), self.original)

    def test_real_cli(self):
        def run(*args, stdin=""):
            return subprocess.run([sys.executable, str(install.__file__), *args],
                                  cwd=self.root, input=stdin, capture_output=True, text=True)
        for selection in ("bad\ny\n", "1,9\ny\n", ""):
            self.assertNotEqual(run(stdin=selection).returncode, 0)
        self.assertFalse(self.target.exists())
        self.assertEqual(run("--target", "claude", "--dry-run").returncode, 0)
        self.assertFalse((self.root / ".claude").exists())
        self.assertEqual(run(stdin="claude\ny\n").returncode, 0)
        self.assertNotEqual(run("--target", "claude").returncode, 0)

    def test_environment_overrides(self):
        alt = self.root / "alternate home"
        with mock.patch.dict(os.environ, CODEX_HOME=str(alt / "a"), CLAUDE_CONFIG_DIR=str(alt / "b")):
            self.invoke("--target", "claude", "--target", "codex")
        self.assertTrue((alt / "b/CLAUDE.md").exists())
        self.assertEqual((alt / "a/AGENTS.md").read_bytes(), self.block)
        self.assertEqual(self.rules.read_bytes(), self.original)

    def test_cursor_existing_rule(self):
        file = self.root / ".cursor/rules/xplicode.mdc"
        file.parent.mkdir(parents=True)
        file.write_bytes(b"personal rule")
        with self.assertRaises(ValueError):
            self.invoke("--target", "cursor", "--project", str(self.root))
        self.assertEqual(file.read_bytes(), b"personal rule")

    def test_interactive_paths(self):
        path = self.root / "notes.md"
        self.invoke(answers=["3,6", str(self.root), str(path), "y"])
        self.assertTrue((self.root / ".cursor/rules/xplicode.mdc").exists())
        self.assertIn(b"# XpliCode", path.read_bytes())

    def test_corrupt_skill(self):
        (self.source / "xplicode/SKILL.md").write_bytes(b"---\nname: xplicode\n---\n")
        with self.assertRaises(ValueError):
            self.invoke("--target", "claude")
        self.assertFalse((self.root / ".claude").exists())

    def test_newline_conversion(self):
        skill = self.source / "xplicode/SKILL.md"
        skill.write_bytes(skill.read_bytes().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
        self.invoke("--target", "gemini")
        generated = (self.root / ".gemini/GEMINI.md").read_bytes()
        self.assertIn(b"## Hands-on work", generated)
        self.assertNotIn(b"description:", generated)
