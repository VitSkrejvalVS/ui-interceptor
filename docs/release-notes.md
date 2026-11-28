# UI Interceptor v3.1.0 — First Public Release

Intercept your UI copy. Edit it. Ship it.

- Browser-based UI copy editing with individual and bulk submission.
- Automatic application screen grouping, persistent anchor navigation and filtered text counts.
- Direct localization updates for simple Apple `.strings` and explicit `.xcstrings` units, without an agent.
- Incremental scanning, cached extraction and stable localization IDs.
- Local change history, conflict-aware undo and targeted queued review for Swift candidates.
- Token-efficient, script-first architecture with standard-library-only Python runtime.
- Hardened loopback server and filesystem boundaries; documented standalone skill installation.

Known limitations: conservative UTF-8 Apple format support; Swift extraction is regex discovery only; complex escapes, plurals, substitutions and other frameworks need agent/manual assistance. Drafts are in memory. Bulk edits may partially succeed. XCStrings JSON may be reformatted. Source and history are separate writes; trusted local filesystem and one process per project required. Application build validation remains separate. See README.md and SECURITY.md.
