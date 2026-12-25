# Installing XpliCode

[Back to the README](README.md)

| Choose | When to use it |
| --- | --- |
| [Skills CLI](#skills-cli) | Your assistant supports skills and you want the quickest setup. |
| [Python installer](#python-installer) | You want an explicit activation rule for Codex or your assistant reads Markdown instructions. |

Use one method per assistant. If you’re switching methods or upgrading from an earlier name, [remove the previous installation](#disable-or-uninstall) and its activation rule first.

## Skills CLI

With Node.js and `npx` installed, run `npx skills add joyboy147/xplicode-agentic-skill` from your project folder. Add `-g` to install across projects. Choose your assistant if prompted.

The [skills CLI](https://github.com/vercel-labs/skills) leaves your assistant’s global instructions unchanged. Automatic activation depends on your assistant and its settings.

## Python installer

Download or clone this repository and open a terminal in its root folder.

The [Python installer](install.py) uses Python 3.9 or newer and the standard library. On Windows, use `py -3` in place of `python3` if needed.

```bash
python3 install.py
```

1. Choose one or more assistants by number or short name, separated by commas. For example, enter `claude,gemini`.
2. Supply a project folder or Markdown file if prompted.
3. Review the paths and type `y` to install. Press Enter to cancel.

If the installer misses your assistant, you can still select it manually.

### Installation options

| Destination | Scope | What changes |
|---|---|---|
| Codex (native skill) | User | Installs `~/.agents/skills/xplicode/` and adds a marked [activation rule](global-instructions.md) to `~/.codex/AGENTS.md` (or `$CODEX_HOME/AGENTS.md` if set). |
| [Claude Code](https://code.claude.com/docs/en/memory) | User | Appends guidance to `~/.claude/CLAUDE.md`, respecting `CLAUDE_CONFIG_DIR`. |
| [Cursor](https://cursor.com/docs/context/rules) | Project | Creates `.cursor/rules/xplicode.mdc` in the selected project as an always-applied rule. This file can be shared through version control. |
| [GitHub Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions) | User | Appends guidance to `~/.copilot/copilot-instructions.md`. |
| [Gemini CLI](https://geminicli.com/docs/cli/gemini-md/) | User | Appends guidance to `~/.gemini/GEMINI.md` for the default context filename. |
| Custom | Your choice | Writes the same guidance to a UTF-8 `.md` file you supply. Choose a file your assistant actually loads. |

All options except Codex add [XpliCode’s instructions](xplicode/SKILL.md) directly to a file your assistant reads.

### Preview or automate installation

Use `--list` for available target names. An explicit `--target` selection runs without a confirmation prompt. Add `--dry-run` to check the paths and conflicts without writing. Repeat `--target` for each destination.

```bash
python3 install.py --list
python3 install.py --target claude --target gemini --dry-run
python3 install.py --target cursor --project "./my project" --dry-run
python3 install.py --target custom --instructions "./assistant-rules.md" --dry-run
```

Remove `--dry-run` to apply the selection. If you already have XpliCode installed for one assistant, select only the new destinations.

## Verify and troubleshoot

Open a fresh chat in the project where you installed XpliCode. Try the [notes app example](README.md#how-it-works) or a similar request in your own project.

| Problem | What to do |
| --- | --- |
| `npx` is missing | Check that Node.js and npm are installed, then reopen your terminal. |
| XpliCode doesn’t activate | Select it in the skill picker or type `$xplicode` where supported. For instruction files, check that your assistant loads the file listed [above](#installation-options). |
| The installer reports an existing copy | Check your current installation before [removing it](#disable-or-uninstall) or switching methods. |
| Your assistant isn’t detected | Enter its number or name in the Python installer menu. |

### If the Python installer stops

- **Before installation**, resolve any reported conflicts or linked destination files before retrying.
- **If a write fails**, the installer tries to undo earlier writes. It skips files that changed in the meantime and prints their paths for you to review.
- **After an interruption**, check the printed paths and backups before retrying. The installer saves backups beside existing instruction files before replacing them.

## Disable or uninstall

Switch to **Build mode** to skip teaching checkpoints in the current chat. For a persistent change, remove XpliCode from the custom instructions or skill settings where you enabled it.

**Skills CLI** — Run `npx skills remove xplicode` in the original project, or `npx skills remove xplicode -g` for a global install.

**Python installer** — Back up the affected files before removing the installation.

- **Instruction files** — remove only the section from `<!-- xplicode:start -->` through `<!-- xplicode:end -->`. Leave other instructions intact.
- **Native skill** — remove the marked activation rule and move `~/.agents/skills/xplicode/` outside the skills directory to uninstall it.
- **Cursor** — move the generated `.cursor/rules/xplicode.mdc` out of the rules folder after checking for later edits.

Keep your learning log. Restore a backup only if it will not overwrite later changes. See [test scenarios and results](TESTS.md) for verification details and limitations.
