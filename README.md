![XpliCode — Learn to build, while you build.](assets/xplicode.svg)

**XpliCode** helps you learn programming while building real projects with an AI coding assistant. As you work, your assistant explains unfamiliar concepts and helps you think through decisions.

Describe your approach in plain language, sketch it in pseudocode, or write a few lines yourself. Your assistant helps turn your ideas into working code and tests them with you.

[Get started](#get-started) · [Choose a mode](#choose-a-mode) · [Read the skill](xplicode/SKILL.md)

## How it works

Suppose you’re adding offline editing to a notes app. Here’s a sample conversation in **Hybrid**.

> **You** — Sync my edits when my phone comes back online.
>
> **Assistant** — The app replaces the whole note on save. If you also edited it on your laptop, the phone could erase those changes. What should happen when the two copies diverge?
>
> **You** — Keep both. I’ll let the user choose later.
>
> **Assistant** — Each save gets a revision number. Your phone started at revision 4 and the server is now at 5. Try describing how to spot the conflict. Plain English is fine. I’ll help with the code.
>
> **You** — Check whether the server revision still matches the one the phone started with.

That rule becomes a small function.

```js
function hasConflict(baseRevision, serverRevision) {
  return baseRevision !== serverRevision;
}
```

The assistant then connects the rule to two checks in the app. An edit based on revision 4 should save normally if the server is still at 4. If the server has reached 5, syncing should preserve both copies.

## Choose a mode

Hybrid starts from what you’ve already said. If your preference is unclear and a walkthrough would change how you tackle a substantial task, the assistant asks once at most per chat. You can say “Write the code and teach me how it works” or “Just build this.” Switch modes at any point by typing the mode name in chat.

| Mode | Your role | What your assistant does |
|---|---|---|
| **Hybrid** (default) | Decide important tradeoffs. | Investigates the problem, explains options, and handles routine implementation and testing. |
| **Learn** | Propose a design, trace a bug, or write a function or test. | Guides you through major steps, offers hints, and reviews your work. |
| **Build** | Delegate the task. | Proceeds without teaching checkpoints. |

Switching to Build preserves unfinished work you chose to write. Say **“Build mode, finish this”** to hand it back. Say **“Skip this checkpoint”** to move past one decision or **“Take over”** to hand back the current step. **“Resume learning”** restores the last Learn or Hybrid mode used in the current chat. New chats default to Hybrid unless you’ve configured another preference.

“Implement cache expiry” keeps the current mode. “Just implement cache expiry without questions” delegates that task. Urgent work, security fixes, and data recovery bypass teaching checkpoints in every mode. Safety checks still apply.

## Get started

### Install with the skills CLI

With Node.js and `npx` installed, run this command from your project folder.

```bash
npx skills add joyboy147/xplicode-agentic-skill
```

If upgrading from an earlier name, remove the old skill and its activation rule before installing to avoid loading both versions. Choose your assistant if prompted. To use XpliCode across projects, add `-g` to the command. Choose one installation scope to avoid duplicate copies.

Open a fresh chat and describe a real coding task. For example, ask how to sync offline edits in a notes app. In **Hybrid**, expect your assistant to investigate and pause for a meaningful decision. Routine work goes straight through unless it’s what you want to learn. Review requests return findings and leave your files unchanged.

The [skills CLI](https://github.com/vercel-labs/skills) installs the skill without changing your assistant’s global instructions. Automatic selection depends on your assistant and its settings. If it misses a request, select **xplicode** in the skill picker or type `$xplicode` where supported. If the skill is missing, check that you opened the project where you installed it.

### Alternative Python installer

Use this option if you want an explicit activation rule or your assistant reads instructions from a Markdown file. Choose one installation method per assistant. If switching methods, [remove the previous installation](#disable-or-uninstall) first.

The [Python installer](install.py) uses Python 3.9 or newer and the standard library. Run it from the repository root. On Windows, use `py -3` in place of `python3` if needed.

```bash
python3 install.py
```

1. Choose one or more assistants by number or short name, separated by commas. For example, enter `claude,gemini`.
2. Supply a project folder or Markdown file if prompted.
3. Review the paths and type `y` to install. Press Enter to cancel.

<details>
<summary>Python installer destinations, options and troubleshooting</summary>

Detection checks commands on your search path and common configuration folders. A folder can remain after an uninstall, and desktop apps may be missed. You can choose any listed destination. Nothing is preselected.

### Installation options

| Destination | Scope | What changes |
|---|---|---|
| Native skill (option 1) | User | Installs `~/.agents/skills/xplicode/` and adds a marked [activation rule](global-instructions.md) to the assistant’s global `AGENTS.md`. |
| [Claude Code](https://code.claude.com/docs/en/memory) | User | Appends guidance to `~/.claude/CLAUDE.md`, respecting `CLAUDE_CONFIG_DIR`. |
| [Cursor](https://cursor.com/docs/context/rules) | Project | Creates `.cursor/rules/xplicode.mdc` in the selected project as an always-applied rule. This file can be shared through version control. |
| [GitHub Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions) | User | Appends guidance to `~/.copilot/copilot-instructions.md`. |
| [Gemini CLI](https://geminicli.com/docs/cli/gemini-md/) | User | Appends guidance to `~/.gemini/GEMINI.md` for the default context filename. |
| Custom | Your choice | Writes the same guidance to a UTF-8 `.md` file you supply. Choose a file your assistant actually loads. |

The menu identifies the native integration by name. The other targets embed the [core instructions](xplicode/SKILL.md) directly, so they do not depend on a skill picker or a particular invocation command. If you only want to try XpliCode in one chat, paste the instructions below the skill metadata instead.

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

</details>

## Learning in your project

Explanations cover one idea at a time. Say **“More help”** for a concrete example or **“Less help”** to try the next step yourself. You can ask for a direct answer at any time.

Try a small piece of code in a language you know. In an unfamiliar language, start with pseudocode or plain words and let the assistant translate. When the parts work together, you may be invited to explain how one input reaches the final result. Ask **“Where do I type?”** for the file and location. A hint or a question about where to type leaves that step yours. After a working change is verified, a different concept may give you another chance to practice. Your assistant handles integration and reports what it verified and what remains untested.

### Optional learning log

Say **“You may update LEARNING.md in this project”** to keep a [project log](LEARNING.md). It records what you did and what help you received. In the notes example, you designed the conflict rule and the assistant wrote the function.

When a later change calls for the same idea, your assistant can give you room to apply it before offering a hint. Say **“Keep notes in chat”** or **“Ignore history”** at any time. XpliCode never automatically commits or publishes your log.

## Disable or uninstall

Switch to **Build mode** to skip teaching checkpoints in the current chat. For a persistent change, remove XpliCode from the custom instructions or skill settings where you enabled it.

**Skills CLI** — Run `npx skills remove xplicode` in the original project, or `npx skills remove xplicode -g` for a global install.

**Python installer** — Back up the affected files before removing the installation.

- **Instruction files** — remove only the section from `<!-- xplicode:start -->` through `<!-- xplicode:end -->`. Leave other instructions intact.
- **Native skill** — remove the marked activation rule and move `~/.agents/skills/xplicode/` outside the skills directory to uninstall it.
- **Cursor** — move the generated `.cursor/rules/xplicode.mdc` out of the rules folder after checking for later edits.

Keep your learning log. Restore a backup only if it will not overwrite later changes. See [test scenarios and results](TESTS.md) for verification details and limitations.

## License

XpliCode is available under the [MIT License](LICENSE).
