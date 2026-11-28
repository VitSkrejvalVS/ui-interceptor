# Screen navigation

Grouping uses exact key overrides, then file overrides, then deterministic inference. Semantic key prefixes such as `onboarding.title` or `settings/save` identify screens. Swift view filenames and selected feature folders provide additional defaults. Generic ambiguous resources appear under Unassigned.

Create `screen-map.json` in the private review directory:

```json
{"keys":{"onboarding.title":"Onboarding","group.title":"Group View"},"files":{"Views/GroupView.swift":"Group View"}}
```

Stop the editor, resolve pending approvals and rescan to reuse extraction cache with the new mappings. Overrides apply consistently across locales sharing a key. This changes grouping only.

The sidebar stays visible beside the independently scrolling editor. On small screens it sits above the editor. Counts reflect the current search, locale and submission filters. Links scroll to screen headings and update the URL fragment. Drafts persist during navigation/filtering in memory; reload or closing the tab loses unsubmitted drafts. Reduced-motion preference disables smooth scrolling. URL fragments are navigation markers for the current page, not persistent cross-session saved filters.
