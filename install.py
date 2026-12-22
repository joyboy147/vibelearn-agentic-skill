"""Install the bundled skill and default instructions without replacing a skill."""
import os
from pathlib import Path
from tempfile import TemporaryDirectory, mkstemp

SOURCE = Path(__file__).resolve().parent


def install():
    skills = Path.home() / ".agents/skills"
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    target = skills / "learning-mode"
    rules = home / "AGENTS.md"
    override = home / "AGENTS.override.md"
    if target.exists() or target.is_symlink():
        raise SystemExit(f"Already present: {target}. Review it before updating.")
    if rules.is_symlink() or (override.exists() and override.stat().st_size):
        raise SystemExit("Review the global instruction link or override first.")
    original = rules.read_bytes() if rules.exists() else None
    prior = original or b""
    if any(key in prior.lower() for key in (b"learning-mode", b"learning mode", b"hybrid mode", b"build mode")):
        raise SystemExit("Review existing mode instructions first.")
    block = (SOURCE / "global-instructions.md").read_bytes()
    if not (block.startswith(b"<!-- learning-mode:start -->") and
            block.rstrip().endswith(b"<!-- learning-mode:end -->")):
        raise SystemExit("Incomplete global instructions.")
    files = {name: (SOURCE / "learning-mode" / name).read_bytes()
             for name in ("SKILL.md", "agents/openai.yaml")}
    if (b"name: learning-mode" not in files["SKILL.md"] or
            b"allow_implicit_invocation: false" not in files["agents/openai.yaml"]):
        raise SystemExit("Incomplete skill or activation policy.")

    skills.mkdir(parents=True, exist_ok=True)
    home.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=skills) as staging, TemporaryDirectory(dir=home) as config:
        folder = Path(staging) / "learning-mode"
        (folder / "agents").mkdir(parents=True)
        for name, data in files.items():
            (folder / name).write_bytes(data)
            if (folder / name).read_bytes() != data:
                raise OSError(f"Failed staging {name}")
        pending = Path(config) / "AGENTS.md"
        pending.write_bytes(prior + (b"\n\n" if prior else b"") + block)
        pending.chmod(0o600 if original is None else rules.stat().st_mode & 0o777)
        if original is not None:
            fd, backup = mkstemp(dir=home, prefix="AGENTS.md.bak.")
            with os.fdopen(fd, "wb") as stream:
                stream.write(original)
            print("Backup:", backup)
        if rules.is_symlink() or (rules.read_bytes() if rules.exists() else None) != original:
            raise SystemExit("Global instructions changed during installation.")
        if target.exists() or target.is_symlink():
            raise SystemExit("Skill appeared during installation.")
        folder.rename(target)
        try:
            pending.replace(rules)
        except BaseException:
            if pending.exists():
                target.rename(folder)
            raise
    print("Installed:", target, rules)


if __name__ == "__main__":
    install()
