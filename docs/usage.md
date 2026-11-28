# Usage

Set `SKILL`, `ROOT` and `REVIEW` as in the README. Keep the review directory private and outside tracked source. It contains extracted app wording, absolute project binding, approvals, cache, mappings and history. Never commit it.

1. Scan: `python3 "$SKILL/copytool.py" scan --root "$ROOT" --review "$REVIEW"`.
2. Inspect printed counts and scan-report.json for skipped files, duplicate IDs and unresolved formats.
3. Launch: `python3 "$SKILL/editor.py" "$REVIEW/catalog.json" --root "$ROOT"`.
4. Open the printed URL. Search, select a language or use the screen sidebar. Counts represent matching entries. Textarea edits remain in memory during navigation and filtering.
5. Submit one entry or all drafts. Native localization changes are written immediately; Swift candidates queue in changes.json. A bulk request may partially succeed; failures remain as drafts.
6. Use per-entry Undo for the latest direct edit. Undo refuses a value changed externally; it does not restore whole files or undo queued manual approvals.
7. Stop the server with Ctrl+C. Resolve queued manual changes against their originals, validate application changes and rescan. Pending approvals block scanning to prevent silent loss.

Legacy native localization queues: use `copytool.py apply --root "$ROOT" --review "$REVIEW"`, inspect apply-report.json, then add `--write`. This path checks whole-file hashes and will not apply Swift manual candidates. The direct browser workflow checks current localized values and reparses locators before replacing them. It can preserve unrelated edits elsewhere in a source file.

Use one process per project; stop the editor before scanning, applying or modifying review files. Source updates use same-directory atomic replacement where supported. Source and review metadata are not a transaction; back up with version control and inspect diffs after interruption. Runtime JSON filenames and legacy ID formulas remain compatible. Review directories with symlink components are now refused.

The included demo contains only invented strings. Copy it to a temporary directory before editing so the shipped example remains unchanged.
