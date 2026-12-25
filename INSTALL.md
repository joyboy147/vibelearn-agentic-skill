# Installing XpliCode

[Back to the README](README.md)

Choose one installation method per assistant. If you’re switching methods or upgrading from an earlier name, [remove the previous installation](#disable-or-uninstall) and its activation rule first.

## Skills CLI

With Node.js and `npx` installed, run `npx skills add joyboy147/xplicode-agentic-skill` from your project folder. Add `-g` to install across projects. Choose your assistant if prompted.

The [skills CLI](https://github.com/vercel-labs/skills) installs the skill without changing your assistant’s global instructions. Automatic selection depends on your assistant and its settings. If it misses a request, select **xplicode** in the skill picker or type `$xplicode` where supported. If the skill is missing, check that you opened the project where you installed it.

## Python installer

Download or clone this repository and open a terminal in its root folder. Use this method for an explicit activation rule or an assistant that reads Markdown instructions.

The [Python installer](install.py) uses Python 3.9 or newer and the standard library. On Windows, use `py -3` in place of `python3` if needed.

```bash
python3 install.py
```

1. Choose one or more assistants by number or short name, separated by commas. For example, enter `claude,gemini`.
2. Supply a project folder or Markdown file if prompted.
3. Review the paths and type `y` to install. Press Enter to cancel.

Detection checks commands on your search path and common configuration folders. A folder can remain after an uninstall, and desktop apps may be missed. You can choose any listed destination. Nothing is preselected.

### Installation options

| Destination | Scope | What changes |
|---|---|---|
| Codex (native skill) | User | Installs `~/.agents/skills/xplicode/` and adds a marked [activation rule](global-instructions.md) to the assistant’s global `AGENTS.md`. |
| [Claude Code](https://code.claude.com/docs/en/memory) | User | Appends guidance to `~/.claude/CLAUDE.md`, respecting `CLAUDE_CONFIG_DIR`. |
| [Cursor](https://cursor.com/docs/context/rules) | Project | Creates `.cursor/rules/xplicode.mdc` in the selected project as an always-applied rule. This file can be shared through version control. |
| [GitHub Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions) | User | Appends guidance to `~/.copilot/copilot-instructions.md`. |
| [Gemini CLI](https://geminicli.com/docs/cli/gemini-md/) | User | Appends guidance to `~/.gemini/GEMINI.md` for the default context filename. |
| Custom | Your choice | Writes the same guidance to a UTF-8 `.md` file you supply. Choose a file your assistant actually loads. |

The other targets embed the [core instructions](xplicode/SKILL.md) directly, so they do not depend on a skill picker or a particular invocation command. If you only want to try XpliCode in one chat, paste the instructions below the skill metadata instead.

### Preview or automate installation

Use `--list` for available target names. An explicit `--target` selection runs without a confirmation prompt. Add `--dry-run` to check the paths and conflicts without writing. Repeat `--target` for each destination.

```bash
python3 install.py --list
python3 install.py --target claude --target gemini --dry-run
python3 install.py --target cursor --project "./my project" --dry-run
python3 install.py --target custom --instructions "./assistant-rules.md" --dry-run
```

Remove `--dry-run` to apply the selection. If you already have XpliCode installed for one assistant, select only the new destinations.

### Verify and troubleshoot

If XpliCode doesn’t activate, check the assistant’s instruction settings, project scope and overrides. File installation and activation are separate checks.

The installer checks all selected destinations before writing. It backs up existing instruction files alongside the originals and prints the backup paths. It stops on duplicate installations, conflicting mode instructions or linked destination files. Review conflicts before retrying. If a write fails, the installer checks earlier destinations before restoring them. It leaves changed files in place and reports their paths for manual review. After an abrupt interruption, inspect the printed paths and backups before retrying.

## Disable or uninstall

Switch to **Build mode** to skip teaching checkpoints in the current chat. For a persistent change, remove XpliCode from the custom instructions or skill settings where you enabled it.

**Skills CLI** — Run `npx skills remove xplicode` in the original project, or `npx skills remove xplicode -g` for a global install.

**Python installer** — Back up the affected files before removing the installation.

- **Instruction files** — remove only the section from `<!-- xplicode:start -->` through `<!-- xplicode:end -->`. Leave other instructions intact.
- **Native skill** — remove the marked activation rule and move `~/.agents/skills/xplicode/` outside the skills directory to uninstall it.
- **Cursor** — move the generated `.cursor/rules/xplicode.mdc` out of the rules folder after checking for later edits.

Keep your learning log. Restore a backup only if it will not overwrite later changes. See [test scenarios and results](TESTS.md) for verification details and limitations.
