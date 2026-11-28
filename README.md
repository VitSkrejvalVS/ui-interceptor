# UI Interceptor

**Intercept your UI copy. Edit it. Ship it.**

UI Interceptor is a token-efficient AI agent skill that extracts user-facing application texts and presents them in a lightweight local browser-based editor.

Navigate directly between application screens, review wording, edit individual texts and apply changes without repeatedly prompting an AI coding agent.

Your code stays local. Your wording stays yours.

Works with **Codex and Claude Code** as a local Agent Skill, or directly from the terminal without an agent.

## Overview

Version **v3.1.0** continues the UI Copy Editor implementation with a public identity, documentation, regression tests and hardened local editing boundaries. Python 3.10–3.14; standard library only at runtime.

## Why UI Interceptor?

Copy review belongs in a focused editor. Deterministic scripts handle extraction and supported localization changes; an agent is needed for semantic decisions, migrations and unsupported source formats. No invented token-saving benchmarks: savings depend on your project and workflow.

## Features

- Local HTML/CSS/JavaScript editor with search, language and submission filters.
- Automatic screen grouping, persistent sidebar, clickable anchors and matching text counts.
- Custom screen mappings and drafts preserved while navigating and filtering.
- Individual and bulk submission; immediate native localization updates.
- Incremental extraction cache, stable localization identifiers and conflict detection.
- Local change history with per-entry undo; queued agent review for Swift candidates.
- Guided centralization using your existing localization system.

## Screenshots

Actual browser captures of the included synthetic demo. No private application data.

![Desktop editor with synthetic screens](docs/screenshots/editor-desktop.png)
![Responsive screen navigation](docs/screenshots/editor-mobile.png)

## Quick start

For Codex:

```bash
git clone https://github.com/VitSkrejvalVS/ui-interceptor.git ~/.agents/skills/ui-interceptor
SKILL="$HOME/.agents/skills/ui-interceptor"
ROOT="/absolute/path/to/your-project"
REVIEW="/absolute/path/to/private-review"
python3 "$SKILL/copytool.py" scan --root "$ROOT" --review "$REVIEW"
python3 "$SKILL/editor.py" "$REVIEW/catalog.json" --root "$ROOT"
```

For Claude Code, clone into `~/.claude/skills/ui-interceptor` and set `SKILL="$HOME/.claude/skills/ui-interceptor"`; the same scan and editor commands apply.

Open the printed `http://127.0.0.1:PORT` URL. Submit immediately changes supported localization source files; use version control and review the diff. Stop with Ctrl+C before rescanning. For a safe demo, copy `examples/demo` to a temporary project and scan that copy.

## Installation

Choose the skill directory for your agent and scope:

| Agent | Global installation directory | Project installation directory |
| --- | --- | --- |
| Codex | `~/.agents/skills/ui-interceptor` | `.agents/skills/ui-interceptor` |
| Claude Code | `~/.claude/skills/ui-interceptor` | `.claude/skills/ui-interceptor` |

For example, install globally for Claude Code:

```bash
git clone https://github.com/VitSkrejvalVS/ui-interceptor.git ~/.claude/skills/ui-interceptor
```

For one Claude Code project, run from its root:

```bash
git clone https://github.com/VitSkrejvalVS/ui-interceptor.git .claude/skills/ui-interceptor
```

[Complete Codex and Claude Code installation commands, ZIP installation, updates and Windows notes](docs/installation.md).

## Codex and Claude Code usage

Invoke the installed skill in your agent:

| Agent | Explicit invocation |
| --- | --- |
| Codex | `$ui-interceptor` |
| Claude Code | `/ui-interceptor` |

Or ask either agent:

```text
Use UI Interceptor to review the application's user-facing texts.
```

Both agents load the same `SKILL.md` and run the bundled Python scripts. They should inspect targeted exceptions instead of reading entire catalogues. Claude Code paths and invocation follow its [official skills documentation](https://code.claude.com/docs/en/skills). [Agent workflow](SKILL.md).

## Standalone terminal usage

The scan and editor commands in Quick start work without an AI agent for native localization edits. Swift source candidates are queued and need manual or agent-assisted resolution. Legacy queues can be checked with:

```bash
python3 "$SKILL/copytool.py" apply --root "$ROOT" --review "$REVIEW"
# After reviewing the report:
python3 "$SKILL/copytool.py" apply --root "$ROOT" --review "$REVIEW" --write
```

[Full workflow and undo](docs/usage.md).

## Screen navigation

Semantic key prefixes, Swift filenames and selected feature folders infer screen names. The persistent sidebar displays counts of currently visible entries; search and language filters update those counts. Custom mappings override inference. [Mapping format and anchors](docs/screen-navigation.md).

## Localization support

Simple Apple localization values can be updated directly with placeholder checks. Centralizing hardcoded strings is an agent-guided migration into your existing localization conventions. [Format details](docs/localization.md).

## Token optimization architecture

`copytool.py` hashes files and reuses unchanged extraction results. `screens.py` groups deterministically. `editor.py` renders the local catalogue, and `direct.py` applies supported edits in Python. Agents read summaries and targeted queued changes. No LLM, model API or third-party runtime service is invoked by these scripts.

## Supported frameworks and formats

| Format / framework | Deterministic native support | Agent-assisted work |
| --- | --- | --- |
| Apple `.strings` | UTF-8, simple JSON-compatible quoted key/value pairs; direct edits | UTF-16, complex escapes or unsupported syntax |
| Apple `.xcstrings` | Explicit `stringUnit.value` localizations; direct edits | Plurals, substitutions, variations and missing units |
| Swift / SwiftUI | Regex discovery of selected UI literal candidates | Verify candidates, resolve keys/comments, centralize and apply source changes |
| React, Vue, Android, Flutter and others | No native extractor or writer | Targeted review and migration with existing project tooling |

Native support is deliberately conservative; it is not universal framework compatibility.

## Security and privacy

Loopback-only server, random per-session write token, Host/Origin checks, request validation, text-only DOM rendering and no static project-file route. Source paths must remain within the selected root; symlinks, hard links and internal directories are refused. Review files are written atomically with restrictive permissions where supported. There is no telemetry and the runtime makes no external network requests. [Security boundaries and reporting](SECURITY.md).

## Known limitations

- Regex discovery can miss strings or find comments/localization keys. Build validation is separate.
- No automatic translation, complete app analysis or automatic centralization.
- Drafts survive navigation and filtering, but not a page reload or browser closure.
- Bulk operations can partially succeed. Source/history/catalogue updates are separate writes; an interrupted session may require rescan and manual recovery.
- XCStrings direct edits normalize JSON formatting. Legacy queued apply refuses ambiguous repeated JSON value tokens.
- Placeholder token preservation is conservative, not a format parser. Markup, backslashes and control characters require manual review.
- Stable localization IDs depend on file path and key/locale; Swift candidate IDs also depend on source offsets.
- One editor per project; trusted local filesystem and user required. Do not run while another process changes source paths. No multi-process locking or protection against a malicious local filesystem race.
- Review directories cannot use symlink components. Reuse legacy review data only for its original project; older IDs and cache version 2 are retained.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for tests and contribution expectations, and [CHANGELOG.md](CHANGELOG.md) for history.

## License

MIT license, copyright © 2026 Vít Skrejval. See [LICENSE](LICENSE).
