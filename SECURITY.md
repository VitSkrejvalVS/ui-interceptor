# Security policy

Report vulnerabilities privately through this repository's GitHub Security Advisory reporting option if enabled. If unavailable, open an issue requesting a private reporting channel without exploit details or private source data. Only the current v3.1.0 release is in scope for fixes.

## Boundaries

- The server binds only 127.0.0.1 on an ephemeral port. Keep its printed URL local.
- Every route validates Host; Origin and Fetch Metadata checks reject foreign contexts. Writes require JSON and a random per-session token. No permissive CORS headers are emitted.
- Requests have bounded payload sizes and socket timeouts; submitted shape, IDs, original values and text types are validated.
- Extracted wording is untrusted data. Browser rendering uses textContent and textarea.value. No template insertion of extracted strings; the server does not serve arbitrary files.
- Source paths must remain under the selected project, have an allowed suffix and avoid internal/hidden directories. Symlinks and hard links are refused. Direct edits re-extract and validate current source locators; legacy apply also checks cached whole-file hashes.
- Review state is bound to a project root. Symlinked review files/directories are refused. JSON state and source replacement use temporary files and atomic rename, where the OS supports it.
- Placeholder changes and complex markup/escapes defer to manual work. Undo checks current source wording and history locator before applying a reverse edit.
- Runtime contains no telemetry, model API, remote assets or external network calls. Git scanning is local. Installation, updates and CI downloads do use the network.

## Trust model and limitations

This is a developer utility for a trusted local account and trusted filesystem. Review catalogues, cache and history are sensitive and must not be shared or committed. One editor per project is supported. Source and metadata are separate transactions; abrupt interruption may require manual recovery. Optimistic checks do not provide process-wide locks. A malicious local process able to change directories concurrently can race checks and replacements; do not run against an adversarial or concurrently restructured filesystem. It is not a sandbox for malicious local users.

Use source control, inspect diffs and run the app's validation. Permission bits are best effort across OSes. Do not expose the server through a tunnel or reverse proxy. No remote collaboration mode is supported.
