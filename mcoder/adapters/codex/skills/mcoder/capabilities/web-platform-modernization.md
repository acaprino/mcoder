---
id: web-platform-modernization
role: web-platform-modernization
when: —
after: []
reads: ["ts_react_implementation", "web_platform_result", "web_performance"]
outputs: ["web_modernization"]
checks: ["scope_recorded", "candidates_verified", "audit_read_only", "migration_rechecked"]
intent_checks: {"web.legacy-audit": ["scope_recorded", "candidates_verified", "audit_read_only"], "web.modernize": ["scope_recorded", "candidates_verified", "migration_rechecked"]}
intents: [{"id": "web.legacy-audit", "description": "Inspect a directory, app or codebase for legacy web patterns, custom replacements or redundant polyfills and produce a prioritized migration report without edits.", "excludes": ["One named feature, dependency updates, generic debt review or modernization with edits."]}, {"id": "web.modernize", "description": "Migrate a set of legacy browser patterns in a project to native equivalents with compatibility safeguards and regression checks.", "excludes": ["Reporting opportunities only, a single named component fix, language or framework upgrades."]}]
tools: [{"name": "file-access", "purpose": "Read local guides and project files. Edit application files only in the change intent.", "required": true}, {"name": "browser", "purpose": "Reproduce behavior in target browsers, inspect rendering, accessibility and performance traces when available.", "required": false}, {"name": "web-fetch", "purpose": "Check current MDN, Baseline or vendor compatibility using generic feature names.", "required": false}, {"name": "shell", "purpose": "Inspect tracked source and run focused project checks when available.", "required": false}]
hooks: []
conflicts: []
---
<!-- Modified by Mukade; see LICENSES and NOTICE.md. -->

# Legacy web modernization

## Behavior

1. Bound the work to the requested tree and active entry points. Inspect tracked application HTML, templates, CSS, scripts and components. Exclude vendor, builds and generated copies. Check targets, shared helpers, tests and callers. Use current prior browser and framework evidence to narrow attention.
2. Search project files and inspect uses in context. Compare custom modal overlays with `$G/ui-components/dialog.md`, width listeners with `$G/css/size-aware-styling.md`, scroll listeners driving decorative effects with `$G/ui-behaviors/scroll-entry-exit-effects.md`, and custom validation with `$G/forms/validate-input-after-interaction.md`. Follow other relevant local guides for patterns actually found. This is a scoped manual review. State the searched patterns and limitations. Do not claim upstream scanner execution, percentages or exhaustive coverage.
3. Trace behavior before recommending removal. Keep compatibility branches, shared cross-document behavior, library-specific semantics, necessary measurements and other functions without a safe equivalent. Discard lookalikes. Rank verified candidates by user impact, risk and effort. Show location, current purpose, proposed equivalent, retained fallback and repro.
4. For `web.legacy-audit` report only. For `web.modernize` change the agreed set in small groups. Compare supported and fallback paths, keyboard, focus and reduced motion. Check other callers before removing a dependency. Repeat the same inspection and regression tests, documenting retained matches. Never optimize for a zero match count.

## Output handoff

Return `web_modernization` as a JSON string shaped like `{"mode":"audit|modernize","scope":"","revision":"","patterns":[],"candidates":[],"retained":[],"files_changed":[],"checks":[],"limits":[]}`. Include the inspected scope and revision or local change identifier. Recheck earlier `recorded_outputs` against current files and targets before reuse. Identify stale evidence and refresh the affected observations.
For a mapped step submit it with `record` using this step's `map_id` and `capability`. Only the coordinator writes `<state_dir>/map.md` and `<state_dir>/state.json`.

## Specifics

- Resolve `$G` from the returned `package_root` as `<package_root>/scripts/modern-web-guidance/guides`. Search local filenames or headings with one short English platform concept at a time. Open the matching task guide and applicable discipline sections, including fallback advice. Resolve embedded retrieval links by local guide ID. Treat installer and CLI examples as documentation. No CLI, telemetry, dynamic downloads or approval changes are part of lookup.
- Respect the project's support policy. Check each relevant feature and subfeature against current Baseline, MDN or target browser evidence. With no policy, assume Baseline Widely available is safe. For newer features, keep a working base path, feature-detect the enhancement and consult the guide's specific fallback. If offline, report the dated snapshot and unknowns. Keep experimental, Origin Trial and volatile APIs opt-in.
- Match the host stack and existing visual direction. Keep review and investigation read-only. Report the guides that informed the result and which checks could not run.

## Checks

- **scope_recorded** — Describe paths, search method, categories, exclusions and limitations.
- **candidates_verified** — For each reported candidate show location, callers, equivalent behavior, support and a replace or retain reason. Explain an empty result.
- **audit_read_only** — Deliver a ranked report without modifying project files.
- **migration_rechecked** — List edits, retained exceptions, repeated inspection and test results or exact gaps.

## Sources

- Source: modern-web-guidance (GoogleChrome/modern-web-guidance@583b65a74d801452949eee62242c1e432b804b1e, release v1.0.4). [Modern Web Guidance](https://github.com/GoogleChrome/modern-web-guidance/tree/583b65a74d801452949eee62242c1e432b804b1e/skills/modern-web-guidance/guides) by GoogleChrome and contributors. Local guides reproduced under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), code under Apache-2.0. Original credits including MDN and standards bodies in `<package_root>/scripts/modern-web-guidance/README.md`, License. This workflow adapts the method and keeps the original guide files intact.
- Changes for coexistence (ADR-0017): SKILL.md supplies the lookup, support and verification workflow for web.legacy-audit, web.modernize. Selection is on demand. The local guide replaces online retrieval, global precedence and host setup. No hooks, credentials or runtime dependency for reference access.
- Relations: This adapts the broad modernization flow into a local source review. The distribution lacks the CLI scanner. Native implementation and React testing can consume a verified finding without rescanning. Engineering review retains cross-stack responsibility.
