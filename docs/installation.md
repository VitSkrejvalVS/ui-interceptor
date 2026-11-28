# Installation

Requires Python 3.10–3.14. Runtime uses only the Python standard library. Git is optional for ZIP installs; scan can use Git to respect ignored files.

## Global

```bash
git clone https://github.com/VitSkrejvalVS/ui-interceptor.git \
  ~/.agents/skills/ui-interceptor
```

## Project-specific

Run from the project root:

```bash
git clone https://github.com/VitSkrejvalVS/ui-interceptor.git \
  .agents/skills/ui-interceptor
```

Install one copy per scope to avoid duplicate skill names. Codex detects changes automatically; restart if discovery does not refresh. These local paths and `$` invocation were checked against [official Codex documentation](https://developers.openai.com/codex/skills) on 2026-11-28. That page currently redirects to OpenAI's shared skills guide, which recommends plugins for wider distribution; this repository intentionally provides the requested standalone skill folder. Frontmatter follows the [Agent Skills specification](https://agentskills.io/specification).

## Release ZIP

Download [ui-interceptor-v3.1.0.zip](https://github.com/VitSkrejvalVS/ui-interceptor/releases/download/v3.1.0/ui-interceptor-v3.1.0.zip), then extract into the chosen skills parent:

```bash
mkdir -p ~/.agents/skills
unzip ui-interceptor-v3.1.0.zip -d ~/.agents/skills
```

For project installation use `.agents/skills` instead. The ZIP contains a top-level `ui-interceptor/` directory. Extract into an empty destination; do not mix files from two versions.

## Update

Stop the editor first. Preserve private review data outside the skill directory.

```bash
git -C ~/.agents/skills/ui-interceptor pull --ff-only
```

For ZIP installations, replace the skill directory with a fresh extracted release. Existing `.ui-copy` data filenames, cache version 2 and localization IDs are preserved where practical. The first operation binds a legacy review to the selected root; confirm you selected its original project. Do not rename localization keys or data fields merely for branding.

## Invocation

```text
$ui-interceptor
```

```text
Use UI Interceptor to review the application's user-facing texts.
```

## Windows

Git clone paths follow the same scope: `%USERPROFILE%/.agents/skills/ui-interceptor` or project `.agents/skills/ui-interceptor`. In PowerShell, use `$env:USERPROFILE` and `py -3` with absolute paths instead of Bash variables and `python3`. Extract using `Expand-Archive`. Browser URL remains loopback-only.
