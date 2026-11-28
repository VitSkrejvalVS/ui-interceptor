# Installation

UI Interceptor works with **Codex and Claude Code** as a local Agent Skill. Both use the same `SKILL.md` and bundled Python scripts; choose the installation directory and invocation for your agent below. You can also run the scripts directly without an agent.

Requires Python 3.10–3.14. Runtime uses only the Python standard library. Git is optional for ZIP installs; scan can use Git to respect ignored files. The browser editor runs on your local machine.

## Codex

Global installation:

```bash
git clone https://github.com/VitSkrejvalVS/ui-interceptor.git \
  ~/.agents/skills/ui-interceptor
```

Project-specific installation, from the project root:

```bash
git clone https://github.com/VitSkrejvalVS/ui-interceptor.git \
  .agents/skills/ui-interceptor
```

Invoke with `$ui-interceptor`. Codex detects skill changes automatically; restart if discovery does not refresh.

## Claude Code

Global installation:

```bash
git clone https://github.com/VitSkrejvalVS/ui-interceptor.git \
  ~/.claude/skills/ui-interceptor
```

Project-specific installation, from the project root:

```bash
git clone https://github.com/VitSkrejvalVS/ui-interceptor.git \
  .claude/skills/ui-interceptor
```

Invoke with `/ui-interceptor`. If the new skill does not appear, run `/reload-skills`.

Install one copy per agent and scope to avoid duplicate skill names. Paths and invocation were checked against the [official Codex documentation](https://developers.openai.com/codex/skills) and [official Claude Code documentation](https://code.claude.com/docs/en/skills) on 2026-11-28. Frontmatter follows the [Agent Skills specification](https://agentskills.io/specification). These instructions cover local coding-agent sessions with filesystem and Python access.

## Release ZIP

Download [ui-interceptor-v3.1.0.zip](https://github.com/VitSkrejvalVS/ui-interceptor/releases/download/v3.1.0/ui-interceptor-v3.1.0.zip), then extract into the chosen skills parent.

Codex, global:

```bash
mkdir -p ~/.agents/skills
unzip ui-interceptor-v3.1.0.zip -d ~/.agents/skills
```

Claude Code, global:

```bash
mkdir -p ~/.claude/skills
unzip ui-interceptor-v3.1.0.zip -d ~/.claude/skills
```

For project installation, use `.agents/skills` for Codex or `.claude/skills` for Claude Code instead. The ZIP contains a top-level `ui-interceptor/` directory. Extract into an empty destination; do not mix files from two versions.

## Update

Stop the editor first. Preserve private review data outside the skill directory.

Codex, global:

```bash
git -C ~/.agents/skills/ui-interceptor pull --ff-only
```

Claude Code, global:

```bash
git -C ~/.claude/skills/ui-interceptor pull --ff-only
```

For a project installation, substitute its `.agents/skills/ui-interceptor` or `.claude/skills/ui-interceptor` path. For ZIP installations, replace the skill directory with a fresh extracted release. Existing `.ui-copy` data filenames, cache version 2 and localization IDs are preserved where practical. The first operation binds a legacy review to the selected root; confirm you selected its original project. Do not rename localization keys or data fields merely for branding.

## Invocation and editor workflow

| Agent | Explicit invocation |
| --- | --- |
| Codex | `$ui-interceptor` |
| Claude Code | `/ui-interceptor` |

Either agent can also use the skill when you ask:

```text
Use UI Interceptor to review the application's user-facing texts.
```

For standalone commands, set `SKILL` to your actual installation directory. For example, after global Claude Code installation:

```bash
SKILL="$HOME/.claude/skills/ui-interceptor"
ROOT="/absolute/path/to/your-project"
REVIEW="/absolute/path/to/private-review"
python3 "$SKILL/copytool.py" scan --root "$ROOT" --review "$REVIEW"
python3 "$SKILL/editor.py" "$REVIEW/catalog.json" --root "$ROOT"
```

For global Codex installation, use `SKILL="$HOME/.agents/skills/ui-interceptor"`. Open the printed loopback URL. Submission writes supported localization changes immediately; manual candidates are queued for review. Keep review data private and stop the editor before rescanning.

## Windows

Use the same agent-specific directories under your user profile or project: `.agents/skills/ui-interceptor` for Codex and `.claude/skills/ui-interceptor` for Claude Code. In PowerShell, use `$env:USERPROFILE` and `py -3` with absolute paths instead of Bash variables and `python3`. Extract using `Expand-Archive`. Browser URL remains loopback-only.
