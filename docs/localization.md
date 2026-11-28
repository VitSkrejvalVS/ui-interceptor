# Localization and extraction

Native extraction supports UTF-8 simple Apple `.strings` key/value declarations and explicit `.xcstrings` localization `stringUnit.value` values. Every locale remains separate. Duplicate IDs are excluded and reported. Empty simple literals are skipped. UTF-16 and Apple-specific escape forms outside JSON-compatible strings need manual conversion/review. Plurals, substitutions and variations are counted as unresolved and must be reviewed with native tooling.

Swift regex discovery covers selected Text, Button, Label, Toggle, Section, navigationTitle, accessibilityLabel/Hint, alert, confirmationDialog, TextField and SecureField calls. These are candidates only; regex can match comments, miss multiline expressions or confuse localization keys with visible values. They are never directly rewritten by the server.

Direct edits preserve recognized printf and brace placeholder tokens (including multiplicity). Markup, backslashes and control characters defer to manual work. This conservative guard is not a full Swift/ICU/printf parser; validate dynamic wording in the application. XCStrings JSON serialization preserves data but normalizes formatting. Legacy apply uses unique JSON value tokens and defers ambiguous duplicates.

For centralization, an agent checks existing localization conventions, migrates verified UI strings into native resources in small batches, and validates target membership, fallbacks, interpolation, plural semantics, accessibility and translations. This is a guided workflow, not an automatic migration feature. Other frameworks require agent/manual assistance using their existing tooling; no native support is claimed.

Localization IDs use the existing file/key or file/key/locale formula. Swift discovery IDs include line and offset and can change after source movement. File renames and semantic key changes also change IDs.
