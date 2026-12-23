# VibeLearn

VibeLearn is a skill for AI coding assistants. Its goal is to help you build software with AI while developing the judgment to design, debug, and maintain it independently.

Your assistant handles routine work and pauses at decisions worth thinking through. You can explain an approach, try writing the code yourself, or hand the task back.

## How it works

Imagine you’re adding offline editing to a notes app. In **Hybrid mode**, the exchange might go like this.

> **You** — Let people edit notes offline and sync them when they reconnect.
>
> **Assistant** — The app currently replaces the entire note on save. If someone edits a note offline on their phone and also changes it on their laptop, syncing the phone could erase the laptop edits. How should we handle that conflict?
>
> **You** — Keep both versions when there’s a conflict. I don’t want users to lose work, and we can leave automatic merging for later.
>
> **Assistant** — Each saved note has a revision number. Your phone started editing revision 4, but the server now has revision 5. Try describing the rule for `hasConflict` in words or pseudocode. I’ll help with the syntax and handle storage and tests.
>
> **You** — If the revisions are different, flag a conflict.
>
> **Assistant** — That catches the edit from the laptop. Does it make sense why we compare the revision the phone started with, or would another example help?

That decision shapes both the implementation and the tests. An edit based on the current revision should sync normally. If the server revision has changed, both versions should remain available.

## Choose a mode

Switch modes at any point by typing the mode name in chat.

| Mode | Your role | What your assistant does |
|---|---|---|
| **Hybrid** (default) | Decide important tradeoffs. | Investigates the problem, explains options, and handles routine implementation and testing. |
| **Learn** | Propose a design, trace a bug, or write a function or test. | Guides you through major steps, offers hints, and reviews your work. |
| **Build** | Delegate the task. | Proceeds without teaching checkpoints. |

Say **“Skip this checkpoint”** to move past one decision or **“Take over”** to hand back a coding exercise. **“Resume learning”** restores the last Learn or Hybrid mode used in the current chat. New chats default to Hybrid unless you’ve configured another preference.

“Implement cache expiry” keeps the current mode. “Just implement cache expiry without questions” delegates that task. Urgent work, security fixes, and data recovery bypass teaching checkpoints in every mode. Safety checks still apply.

## Get started

The [installer](install.py) uses Python 3.9 or newer and the standard library. Run it from the repository root. On Windows, use `py -3` in place of `python3` if needed.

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
| Native skill (option 1) | User | Installs `~/.agents/skills/vibelearn/` and adds a marked [activation rule](global-instructions.md) to the assistant’s global `AGENTS.md`. |
| [Claude Code](https://code.claude.com/docs/en/memory) | User | Appends guidance to `~/.claude/CLAUDE.md`, respecting `CLAUDE_CONFIG_DIR`. |
| [Cursor](https://cursor.com/docs/context/rules) | Project | Creates `.cursor/rules/vibelearn.mdc` in the selected project as an always-applied rule. This file can be shared through version control. |
| [GitHub Copilot CLI](https://docs.github.com/en/copilot/how-tos/copilot-cli/customize-copilot/add-custom-instructions) | User | Appends guidance to `~/.copilot/copilot-instructions.md`. |
| [Gemini CLI](https://geminicli.com/docs/cli/gemini-md/) | User | Appends guidance to `~/.gemini/GEMINI.md` for the default context filename. |
| Custom | Your choice | Writes the same guidance to a UTF-8 `.md` file you supply. Choose a file your assistant actually loads. |

The menu identifies the native integration by name. The other targets embed the [core instructions](vibelearn/SKILL.md) directly, so they do not depend on a skill picker or a particular invocation command. If you only want to try VibeLearn in one chat, paste the instructions below the skill metadata instead.

### Preview or automate installation

Use `--list` for available target names. An explicit `--target` selection runs without a confirmation prompt. Add `--dry-run` to check the paths and conflicts without writing. Repeat `--target` for each destination.

```bash
python3 install.py --list
python3 install.py --target claude --target gemini --dry-run
python3 install.py --target cursor --project "./my project" --dry-run
python3 install.py --target custom --instructions "./assistant-rules.md" --dry-run
```

Remove `--dry-run` to apply the selection. If you already have VibeLearn installed for one assistant, select only the new destinations.

### Verify and troubleshoot

Open a new chat in the selected assistant and ask it to design a job queue that retries failed jobs. Check whether it uses Hybrid and pauses to discuss a meaningful decision. If it does not, check the assistant’s instruction settings, project scope and overrides. File installation and activation are separate checks.

The installer checks all selected destinations before writing. It backs up existing instruction files alongside the originals and prints the backup paths. It stops on duplicate installations, conflicting mode instructions or linked destination files. Review conflicts before retrying. If a write fails, the installer attempts to restore earlier changes. After an abrupt interruption, inspect the printed paths and backups before retrying.


## Practice and progress

VibeLearn adjusts hints to what you’ve shown you understand. If you’ve already explained how to handle out-of-order search results, a later dashboard task might give you a chance to recognize the same problem independently. Say **“More help”** or **“Less help”** to adjust the guidance.

Lessons cover one idea at a time. If an explanation doesn’t click, your assistant can walk through a concrete input, show a small table, or help you complete a line. If you’re stuck, it shows the solution and explains the key step. You can ask for the answer at any time.

As you gain confidence, practice can progress from watching an example to predicting results, implementing a small part and debugging independently. A quick prediction can replace a yes-or-no check. There’s no fixed sequence or score.

Practice stays small. Your assistant picks one useful activity for the current task.

| Skill | Example |
|---|---|
| Reasoning | Predict what happens when two devices save the same note. |
| Implementation | Fill in one comparison in a helper, then try writing a small test on a later task. |
| Engineering | Trace a submitted email from a form to storage, or run a check and interpret the failure. |

If you’re new to the editor, ask “Where do I type?” for the file, a search phrase and the line to change. Say **“Ready”** after saving or paste your attempt. If you usually explain solutions in words, the next exercise might include a blank in real code. Plain language and pseudocode are still welcome. Say **“Take over”** to hand back the exercise.

### After a change

In Learn and Hybrid, your assistant connects a few lines of the finished code to your reasoning. If you’re worried about editing a file, it first explains what will stay intact and how it will check the change.

When useful, you’ll get one safe check you can repeat, with the location and expected result. Your assistant still runs its own checks. If a test could reach a live service, it checks the destination first and uses an isolated alternative when needed. When another person changes the same code, it preserves compatible edits and asks about conflicting intent before overwriting anything.

For important fixes, expect a distinction between what was verified, what remains untested and what still fails. For example, a double-click fix should prevent duplicate orders while allowing a customer to intentionally buy the same item twice. Testing a local example alone cannot establish that the live checkout is safe to release.

### Optional learning log

To keep a project-specific record, say **“You may update LEARNING.md in this project.”** The [log template](LEARNING.md) separates what you did from how much help you needed. For example, you might independently design a retry rule while your assistant writes the code. That demonstrates design reasoning. Your implementation skills are still untested.

| Capability | Assistance | Evidence | Status |
|---|---|---|---|
| Design | Independent | Distinguished a retry from a second purchase | Demonstrated |
| Test design | Hint | Added a failure case after a prompt about timeouts | Practiced |

On a later visit, a different feature may give you a chance to apply the idea before you see a hint. If you already know the technique, your assistant can focus on a harder question, such as how to test recovery after a restart. For an algorithm, it might ask how the cost changes as input grows.

Earlier log entries stay intact. Missing assistance information is treated as unknown. There’s no schedule, ability score or assumption that a previous success proves lasting mastery.

You can also say **“Keep notes in chat”** or **“Ignore history.”** VibeLearn uses only notes you identify as yours and never automatically commits or publishes learning records.

## Disable or uninstall

Switch to **Build mode** to skip teaching checkpoints in the current chat. For a persistent change, remove VibeLearn from the custom instructions or skill settings where you enabled it.

Back up the affected files before removing a persistent installation.

- **Instruction files** — remove only the section from `<!-- vibelearn:start -->` through `<!-- vibelearn:end -->`. Leave other instructions intact.
- **Native skill** — remove the marked activation rule to keep manual access, or also move `~/.agents/skills/vibelearn/` outside the skills directory to uninstall it.
- **Cursor** — move the generated `.cursor/rules/vibelearn.mdc` out of the rules folder after checking for later edits.

Keep your learning log. Restore a backup only if it will not overwrite later changes. See [test scenarios and results](TESTS.md) for verification details and limitations.
