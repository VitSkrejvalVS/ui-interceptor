# Contributing

Use Python 3.10–3.14. Runtime dependencies must remain standard-library only. Keep localization IDs and legacy review filenames compatible unless a migration is documented.

```bash
python3 -m unittest discover -s tests -v
```

Tests use synthetic temporary projects. Symlink tests skip if the OS/user cannot create symlinks. Browser checks are development-only and use Playwright:

```bash
npm ci
npx playwright install chromium
npm run test:browser
```

Browser tests copy the shipped synthetic demo into a temporary project. No private app data belongs in tests, screenshots, issues or commits. Test source boundaries, conflicts, undo, placeholders and UI behavior for relevant changes. Avoid loading large catalogues through an agent. Validate affected real applications separately.

Send focused pull requests describing behavior and validation. Security reports follow SECURITY.md. Contributions are under the repository's MIT license.
