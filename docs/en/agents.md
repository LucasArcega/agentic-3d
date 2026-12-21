# Using the project with other agents

The repository was born in Claude Code, but its knowledge is Markdown and its tools are terminal scripts. This guide shows how
each agent enters the project and how to adapt the skills to a new tool. In Portuguese: `docs/agentes.md`.

## How the pieces fit

| Content | Source (edit here) | For other agents |
|---|---|---|
| Constraints, workflow, index | `CLAUDE.md` | `AGENTS.md` tells them to read it |
| Skills | `.claude/skills/<name>/SKILL.md` | `.agents/skills/<name>/SKILL.md` (generated) |
| Roles (reviewer, verifier, meter) | `.claude/agents/<role>.md` | `.opencode/agents/<role>.md` (generated) |
| Rules per file type | `.claude/rules/*.md` | table in `AGENTS.md` (generated) |
| Sculta MCP server | `.mcp.json` | `opencode.json`, `.gemini/settings.json` |
| Pipeline knowledge | `docs/` | same for everyone |

Adapters are pointers: they never copy the procedure, so they do not go stale. `python tools/check_skills.py` reports any that
differ from the source. Skills and `CLAUDE.md` are mostly in Brazilian Portuguese.

## Getting started

Install the dependencies (`docs/en/installation.md`), check with `python tools/check_setup.py` and open the agent at the root.

| Agent | What it reads | Note |
|---|---|---|
| OpenCode | `AGENTS.md`, `opencode.json` (adds `CLAUDE.md`), skills in `.claude/skills` and `.agents/skills`, `.opencode/agents` | When both folders have the same name, `.agents` wins, and it points to the source |
| Codex | `AGENTS.md`, `.agents/skills` | No subagents configured: follow "Sem subagentes" in `AGENTS.md` |
| Gemini CLI | `AGENTS.md` and `CLAUDE.md` (through `.gemini/settings.json`), `.agents/skills` | No subagents configured |
| Other | point it to `AGENTS.md` | See "New tool" |

First request, to check that everything was read: "Which rules must I read before editing `shared/materials/corduroy.tres`, and
which skill validates it?". The right answer names `materiais-e-assets.md`, `realismo-nivel-4.md` and the `validate` skill.

- **Model:** `image-to-plan`, `item-match` and the `visual-reviewer` and `plan-verifier` roles need a model with vision. OpenCode
  agents inherit the session model; to pin another, set it in your global `opencode.json`.
- **System:** the MCP command uses `cmd /c` (Windows). On Linux or macOS, drop `cmd` and `/c`.
- **OpenCode syntax:** its docs already describe a newer format (`permissions`, `mcp.servers`). We use the previous one
  (`permission`, `mcp.<name>`), which the official schema still accepts, marked as deprecated. If a future version refuses it,
  change `agent_adapter()` in `tools/check_skills.py` and `opencode.json`.

## Adapting a Claude skill

Steps for the agent doing the adaptation:

1. **Read the whole source**, with the files it cites. The `name` and `description` frontmatter says when to use it.
2. **Separate procedure from tooling.** `python tools/...` commands, numeric gates, stage order and stop criteria apply to
   everyone and do not change. Tool, model and agent names belong to Claude.
3. **Translate only the second part** with the "Equivalências" table in `AGENTS.md`. Missing a row? Add it there, not in the skill.
4. **Decide what to do about what your tool lacks:** replace it with a terminal command; if that is impossible, declare the step
   pending. Never skip a gate silently, and never call your own review independent.
5. **Prefer a pointer to a copy.** Write your own version only if the tool cannot read another file.
6. **Test** with a small real request and check that the right skill was picked.

Example, the review step of `item-match`:

| In the skill | In OpenCode | Without subagents |
|---|---|---|
| `visual-reviewer` in `comparador` mode, given only the pair PNG | `visual-reviewer` subagent, with the same PNG and the stage | open the PNG, follow `.claude/agents/visual-reviewer.md` and record "own review" |

### New or changed skill

1. Edit or create `.claude/skills/<name>/SKILL.md`. Lowercase name with hyphens, same as the folder, up to 64 characters;
   one-line `description`, up to 1024 characters, without `<` or `>`, saying when to use it.
2. Write actions ("run", "read", "compare"), not one agent's tool names. Then there is nothing to adapt.
3. Sync and check:
   ```
   python tools/check_skills.py --sync
   python tools/check_skills.py
   python -m unittest discover -s tests
   ```
4. Restart the agent if its skill list is cached.

Roles in `.claude/agents` and rules in `.claude/rules` follow the same path. Third-party skills keep `LICENSE`, `ORIGEM.md` and
`UPSTREAM.md`.

## New tool

1. Find in its docs: instruction file, skill folder, subagent format and MCP format.
2. Does it read `AGENTS.md`? Nothing to do. If not, set the file name or create a one-line file that says to read `AGENTS.md`.
3. Does it read `.agents/skills`? Nothing to do. If not, generate the pointers in its folder: add the destination to
   `tools/check_skills.py`, reusing `adapter()`.
4. Does it have subagents? Write a function like `agent_adapter()`, with permissions derived from the `tools` field.
5. Register the `sculta` MCP server, or use the terminal.
6. Add the row to the "Getting started" table here and to "Começar" in `docs/agentes.md`.

## What does not carry over

- The hook that reminds you to record each round: follow the row in `AGENTS.md`.
- Claude's memory and personal permissions (`settings.local.json`).
- Automatic loading of rules by path: use the table in `AGENTS.md`.
- Model choice per task: adjust it to your tool.
