# VibeLearn

VibeLearn is one skill with three modes. Learn guides your practice, Hybrid shares decisions, and Build skips teaching checkpoints. Start a new coding chat. If discovery is slow, restart Codex and invoke `$vibelearn` explicitly. The default is guidance and can be affected by project instructions.

| Say | Effect |
|---|---|
| Hybrid mode | Default in new chats. Decide important tradeoffs and let Codex handle routine work. |
| Learn mode | Propose the design and try a meaningful function or test. |
| Build mode | Continue without teaching checkpoints. |
| Skip this checkpoint | Release one decision. Ask for the full answer whenever useful. |
| Resume learning | Restore the last active Learn or Hybrid mode in this chat, falling back to Hybrid. |

For example, ask “Learn mode. Help me stop stale search results replacing newer ones.” Describe the data flow in words. For a bug, ask for the next hint or the fix. Mode history stays in the current chat unless you set an explicit supported preference.

## How practice adapts

In Learn and Hybrid, Codex adjusts help for each concept. If you struggled with cache expiry, it might trace one entry at its deadline. Once you can explain that boundary independently, the next relevant question might concern stale data during a network failure. Say “more help” or “less help” at any time.

A relevant earlier topic can replace a normal question. Codex uses this chat and notes you identify as yours. In a shared project, ambiguous entries are ignored. When an idea reappears in a different feature, you can try applying it before Codex names the pattern. Say “ignore history” for a fresh start. Without notes, a new chat may have no evidence of earlier practice.

On a multi-step feature, expect an optional coding invitation after you explain a sound approach and there’s a small piece you can test. Usually you’ll get one offer across the feature, even if you decline. You can also say “let me try.” Edit the file and say “ready,” or paste your attempt for review. Codex checks your work and gives you a chance to revise. Say “no thanks” or “take over” to have Codex finish that unit while preserving your edits. Later open decisions still get their own checkpoint. Build and urgent work bypass these exercises.

## Manual activation in the CLI

In an interactive session, select `$vibelearn` from the skill picker. For a one-shot command, single quotes keep Bash from expanding `$vibelearn` as a variable.

```bash
codex exec '$vibelearn Help me design a search cache'
```

If a project also has a skill named `vibelearn`, the short name can be ambiguous. Use this command to select the installed user copy even when the global default is disabled. The backslash keeps the dollar sign literal while the shell expands your home directory.

```bash
codex exec "[\$vibelearn]($HOME/.agents/skills/vibelearn/SKILL.md) Help me design a search cache"
```

Keep installation test copies outside the project you use for discovery checks. You do not need to delete a project's own skill.

## Optional practice log

Say “Keep notes in chat” or “You may update LEARNING.md in this project.” With permission, use [the blank template](LEARNING.md) in the project root. After a meaningful event, record the date, concept, brief evidence, status and next exercise. For example, “Explained why an older response must be ignored” can support demonstrated. Revisit entries marked `needs review` at the next related task. Keep private details out and exclude the log from commits unless explicitly requested.

## Install on another machine

Use the [user skill folder](https://learn.chatgpt.com/docs/build-skills) and [global instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md). From VibeLearn, inspect the target instructions first. Resolve any conflicting preferences with the owner before proceeding. Run the following from VibeLearn with Python 3. The installer checks the source files, stages both changes, backs up existing instructions and rolls back the skill if publishing the instructions fails. It stops on an existing installation, conflicting mode instructions or a nonempty override.

```bash
python3 install.py
```

For a missing source file, restore it and rerun. If an older installation left partial files, inspect and back them up first. Move the incomplete skill out of the skills folder and remove only its marked instruction block before reinstalling.

## Disable or uninstall

Use Build mode for the current chat. To disable the global default, back up the active Codex home’s AGENTS.md and remove only the section from `<!-- vibelearn:start -->` through `<!-- vibelearn:end -->`. The installed policy disables implicit selection. In a new chat without that global rule or another explicit instruction, use `$vibelearn` to opt in manually. If there are duplicate names, use the explicit path command above. For a full uninstall also move `~/.agents/skills/vibelearn` outside the skills directory. Keep unrelated instructions and project logs. Restore a backup only if no later edits would be lost. Start a fresh chat to verify.

See [acceptance checks and results](TESTS.md).
