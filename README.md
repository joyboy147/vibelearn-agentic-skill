# VibeLearn

Learning Mode helps you practice engineering decisions while Codex handles routine edits and tests. Start a new coding chat. If discovery is slow, restart Codex and invoke `$learning-mode` explicitly. The default is guidance and can be affected by project instructions.

| Say | Effect |
|---|---|
| Hybrid mode | Default in new chats. Decide important tradeoffs and let Codex handle routine work. |
| Learn mode | Explain your approach before each major step. |
| Build mode | Continue without teaching checkpoints. |
| Skip this checkpoint | Release one decision. Ask for the full answer whenever useful. |
| Resume learning | Restore the last learning mode in this chat, falling back to Hybrid. |

For example, ask “Learn mode. Help me stop stale search results replacing newer ones.” Describe the data flow in words. For a bug, ask for the next hint or the fix. Mode history stays in the current chat unless you set an explicit supported preference.

## How practice adapts

In Learn and Hybrid, Codex adjusts help for each concept. If you struggled with cache expiry, it might trace one entry at its deadline. Once you can explain that boundary independently, the next relevant question might concern stale data during a network failure. Say “more help” or “less help” at any time.

A relevant earlier topic can replace a normal question. Codex uses this chat and permitted notes in this project. Say “ignore history” for a fresh start. Without notes, a new chat may have no evidence of earlier practice.

On a multi-step feature, expect an optional coding invitation after you explain a sound approach and there’s a small piece you can test. Usually you’ll get one offer across the feature, even if you decline. You can also say “let me try.” Edit the file and say “ready,” or paste your attempt for review. Codex checks your work and gives you a chance to revise. Say “take over” to have it finish. Build and urgent work bypass these exercises.

## Manual activation in the CLI

In an interactive session, select `$learning-mode` from the skill picker. For a one-shot command, single quotes keep Bash from expanding `$learning` as a variable.

```bash
codex exec '$learning-mode Help me design a search cache'
```

If a project also has a skill named `learning-mode`, the short name can be ambiguous. Use this command to select the installed user copy even when the global default is disabled. The backslash keeps the dollar sign literal while the shell expands your home directory.

```bash
codex exec "[\$learning-mode]($HOME/.agents/skills/learning-mode/SKILL.md) Help me design a search cache"
```

Keep installation test copies outside the project you use for discovery checks. You do not need to delete a project's own skill.

## Optional practice log

Say “Keep notes in chat” or “You may update LEARNING.md in this project.” With permission, use [the blank template](LEARNING.md) in the project root. After a meaningful event, record the date, concept, brief evidence, status and next exercise. For example, “Explained why an older response must be ignored” can support demonstrated. Revisit entries marked `needs review` at the next related task. Keep private details out and exclude the log from commits unless explicitly requested.

## Install on another machine

Use the [user skill folder](https://learn.chatgpt.com/docs/build-skills) and [global instructions](https://learn.chatgpt.com/docs/agent-configuration/agents-md). From VibeLearn, inspect the target instructions first. Resolve any conflicting preferences with the owner before proceeding. Run this Bash block once in a subshell. It stops on an override, existing skill or likely duplicate and backs up existing instructions.

```bash
(
set -eu
skill="$HOME/.agents/skills/learning-mode"
rules="${CODEX_HOME:-$HOME/.codex}/AGENTS.md"
test ! -s "$(dirname "$rules")/AGENTS.override.md"
test ! -L "$rules"
if test -e "$rules"; then
  ! grep -qiE 'learning.mode|hybrid mode|build mode' "$rules" || exit 1
  cp -p -- "$rules" "$(mktemp "$rules.bak.XXXXXX")"
fi
mkdir -p "$(dirname "$skill")" "$(dirname "$rules")"
mkdir "$skill"
cp -R learning-mode/SKILL.md learning-mode/agents "$skill/"
if test -s "$rules"; then printf '\n\n' >> "$rules"; fi
cat global-instructions.md >> "$rules"
cmp learning-mode/SKILL.md "$skill/SKILL.md"
cmp learning-mode/agents/openai.yaml "$skill/agents/openai.yaml"
tail -n 5 "$rules" | cmp global-instructions.md -
)
```

## Disable or uninstall

Use Build mode for the current chat. To disable the global default, back up the active Codex home’s AGENTS.md and remove only the section from `<!-- learning-mode:start -->` through `<!-- learning-mode:end -->`. The installed policy disables implicit selection. In a new chat without that global rule or another explicit instruction, use `$learning-mode` to opt in manually. If there are duplicate names, use the explicit path command above. For a full uninstall also move `~/.agents/skills/learning-mode` outside the skills directory. Keep unrelated instructions and project logs. Restore a backup only if no later edits would be lost. Start a fresh chat to verify.

See [acceptance checks and results](TESTS.md).
