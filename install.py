"""Install XpliCode only for explicitly selected coding assistants."""
import argparse
import os
import re
import shutil
import sys
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory, mkstemp

SOURCE = Path(__file__).resolve().parent
TOOLS = {
    "codex": ("Codex", ("codex",)),
    "claude": ("Claude Code", ("claude",)),
    "cursor": ("Cursor (project rule)", ("cursor", "cursor-agent")),
    "copilot": ("GitHub Copilot CLI", ("copilot",)),
    "gemini": ("Gemini CLI", ("gemini",)),
    "custom": ("Custom Markdown file", ()),
}
START, END = b"<!-- xplicode:start -->", b"<!-- xplicode:end -->"


def config(key):
    env = {"codex": "CODEX_HOME", "claude": "CLAUDE_CONFIG_DIR"}.get(key)
    if env and os.environ.get(env):
        return Path(os.environ[env]).expanduser().absolute()
    return Path.home() / ("." + key)


def menu():
    print("XpliCode - select one or more destinations")
    for index, (key, (label, commands)) in enumerate(TOOLS.items(), 1):
        detected = commands and (config(key).is_dir() or any(map(shutil.which, commands)))
        print(f"{index}. {label} [{key}]" + (" (detected)" if detected else ""))


def read_target(path):
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError(f"Expected a regular file: {path}")
    return path.read_bytes() if path.exists() else None


def valid_policy(data):
    # Accept only the flat, two-space-indented sections shipped in our bundle.
    # Reject unsupported YAML instead of guessing what a YAML loader would see.
    sections = {}
    current = None
    for line in data.decode("utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if re.fullmatch(r"(interface|policy): *", line):
            name = line.rstrip()[:-1]
            if name in sections:
                return False
            current = sections[name] = {}
            continue
        field = re.fullmatch(r"  ([a-z_]+): +(.+)", line)
        if current is None or not field or field[1] in current:
            return False
        current[field[1]] = field[2].strip()
    return (sections.get("policy") == {"allow_implicit_invocation": "true"}
            and "allow_implicit_invocation" not in sections.get("interface", {}))


def plan(keys, project=None, custom=None):
    source = SOURCE / "xplicode"
    skill = (source / "SKILL.md").read_bytes()
    header, sep, body = skill.replace(b"\r\n", b"\n").partition(b"\n---\n")
    skill.decode("utf-8")
    # The bundled metadata uses one plain, single-line description.
    metadata = re.fullmatch(rb"---\nname: xplicode\ndescription: +([A-Za-z][^\r\n#:]*)", header)
    if (not sep or not metadata or not body.strip().startswith(b"# XpliCode\n")
            or metadata[1].strip().lower() in {b"null", b"true", b"false", b"yes", b"no", b"on", b"off"}):
        raise ValueError("Incomplete skill.")
    guidance = (START + b"\n" + body.strip() + b"\n" + END + b"\n").replace(
        b"# XpliCode\n", b"# XpliCode\n\nApply this guidance to coding, debugging, code review and software design. "
        b"Answer unrelated requests normally.\n", 1)
    changes = {}
    destinations = set()

    def add(path, block, append=True):
        path = path.expanduser().absolute()
        if path.parent.resolve() / path.name in (source / "SKILL.md", SOURCE / "global-instructions.md"):
            raise ValueError("Choose a destination outside the bundled instructions.")
        if append and not block.startswith(START):
            raise ValueError("Missing instruction marker.")
        resolved = path.parent.resolve() / path.name
        if resolved in destinations:
            raise ValueError(f"Overlapping destinations: {path}")
        destinations.add(resolved)
        old = read_target(path)
        if old is not None:
            if not append:
                raise ValueError(f"Already present: {path}")
            old.decode("utf-8")
            if b"\0" in old or any(k in old.lower() for k in (b"xplicode", b"hybrid mode", b"build mode")):
                raise ValueError(f"Review existing content before installing: {path}")
            if b"\r\n" in old:
                block = block.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
        separator = b"\r\n\r\n" if old and b"\r\n" in old else b"\n\n"
        changes[path] = (old, (old + separator if old else b"") + block)

    for key in keys:
        if key == "codex":
            home = config(key)
            folder = Path.home() / ".agents/skills/xplicode"
            if folder.exists() or folder.is_symlink():
                raise ValueError(f"Skill already present: {folder}")
            if read_target(home / "AGENTS.override.md"):
                raise ValueError("Review AGENTS.override.md before installing.")
            policy = (source / "agents/openai.yaml").read_bytes()
            block = (SOURCE / "global-instructions.md").read_bytes()
            if not valid_policy(policy) or not block.rstrip().endswith(END):
                raise ValueError("Incomplete activation policy or instructions.")
            add(folder / "SKILL.md", skill, False)
            add(folder / "agents/openai.yaml", policy, False)
            add(home / "AGENTS.md", block)
        elif key == "cursor":
            if not project or not Path(project).expanduser().is_dir():
                raise ValueError("Cursor requires an existing --project directory.")
            root = Path(project).expanduser().resolve()
            path = root / ".cursor/rules/xplicode.mdc"
            if root not in path.resolve().parents:
                raise ValueError("Cursor rules directory points outside the project.")
            add(path, b"---\ndescription: XpliCode coding guidance\nalwaysApply: true\n---\n" + guidance, False)
        elif key == "custom":
            if not custom or Path(custom).suffix.lower() != ".md":
                raise ValueError("Custom installation requires --instructions PATH.md")
            add(Path(custom), guidance)
        else:
            filename = {"claude": "CLAUDE.md", "gemini": "GEMINI.md",
                        "copilot": "copilot-instructions.md"}[key]
            add(config(key) / filename, guidance)
    return changes


def remove_empty(path):
    try:
        path.rmdir()
    except OSError:
        pass  # Never remove a directory containing someone else's files.


def rollback(path, published, restore):
    try:
        if read_target(path) != published:
            print(f"Rollback skipped changed destination: {path}", file=sys.stderr)
            return
        if restore is None:
            path.unlink()
        else:
            restore.replace(path)
    except (OSError, ValueError) as error:
        print(f"Could not roll back {path}: {error}", file=sys.stderr)


def publish(changes):
    # Stage on each destination's filesystem. Undo earlier writes on failure.
    with ExitStack() as dirs, ExitStack() as temporary, ExitStack() as undo:
        staged = {}
        for path, (old, data) in changes.items():
            for parent in reversed(path.parents):
                if not parent.exists():
                    parent.mkdir()
                    dirs.callback(remove_empty, parent)
            stage = Path(temporary.enter_context(TemporaryDirectory(dir=path.parent))) / path.name
            stage.write_bytes(data)
            stage.chmod(0o600 if old is None else path.stat().st_mode & 0o777)
            if stage.read_bytes() != data:
                raise OSError(f"Staging failed: {path}")
            staged[path] = stage
        for path, stage in staged.items():
            old, published = changes[path]
            restore = None
            if old is not None:
                fd, name = mkstemp(dir=path.parent, prefix=path.name + ".bak.")
                with os.fdopen(fd, "wb") as stream:
                    stream.write(old)
                print("Backup:", name)
                restore = stage.with_name("original")
                restore.write_bytes(old)
                restore.chmod(stage.stat().st_mode & 0o777)
            if read_target(path) != old:
                raise ValueError(f"Destination changed before publication: {path}")
            stage.replace(path)
            undo.callback(rollback, path, published, restore)
        undo.pop_all()
        dirs.pop_all()
    print("Installed XpliCode.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true", help="Show detection results without writing")
    parser.add_argument("--target", choices=TOOLS, action="append", help="Repeat for multiple assistants")
    parser.add_argument("--project", help="Existing project directory for Cursor")
    parser.add_argument("--instructions", help="Custom user or project Markdown file")
    parser.add_argument("--dry-run", action="store_true", help="Check and preview without writing")
    args = parser.parse_args(argv)
    if args.list:
        menu()
        return
    keys = args.target
    if not keys:
        menu()
        selection = input("Numbers or names, comma separated (Enter cancels): ").strip()
        if not selection:
            return
        choices = {str(i): k for i, k in enumerate(TOOLS, 1)}
        keys = [choices.get(s.strip(), s.strip().lower()) for s in selection.split(",")]
        if not all(k in TOOLS for k in keys):
            parser.error("Unknown selection.")
        if "cursor" in keys and not args.project:
            args.project = input("Existing project directory: ").strip()
        if "custom" in keys and not args.instructions:
            args.instructions = input("Markdown file path: ").strip()
    if (args.project and "cursor" not in keys) or (args.instructions and "custom" not in keys):
        parser.error("Specify the corresponding target for each path.")
    changes = plan(dict.fromkeys(keys), args.project, args.instructions)
    for path, (old, _) in changes.items():
        print("Create" if old is None else "Append to", path)
    if args.dry_run:
        return
    if not args.target and input("Install these destinations? [y/N] ").strip().lower() not in ("y", "yes"):
        return
    publish(changes)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, EOFError, KeyboardInterrupt) as error:
        sys.exit(f"Installation stopped: {error or 'cancelled'}")
