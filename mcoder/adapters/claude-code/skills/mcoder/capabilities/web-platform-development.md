---
id: web-platform-development
role: web-platform-development
when: —
after: []
reads: ["ts_react_implementation", "ts_react_review_report", "web_modernization", "web_performance", "library_documentation"]
outputs: ["web_platform_result"]
checks: ["guide_and_targets", "behavior_preserved", "implementation_verified", "review_read_only"]
intent_checks: {"web.implement": ["guide_and_targets", "behavior_preserved", "implementation_verified"], "web.review": ["guide_and_targets", "behavior_preserved", "review_read_only"]}
intents: [{"id": "web.implement", "description": "Implement or repair native HTML, CSS, DOM, Web Components and browser APIs, including forms, accessible overlays and cross-browser fallbacks. Use for a feature that fails on a target browser.", "excludes": ["Read-only advice or review.", "React state, hooks, types, Vite, visual design direction and extension APIs.", "Broad legacy sweeps and metric-led performance work."]}, {"id": "web.review", "description": "Explain or assess a specific native web feature, accessibility behavior, browser support or fallback strategy. Give evidence and recommendations without edits.", "excludes": ["A broad legacy audit, Web Vitals diagnosis or TypeScript/React correctness review.", "Requests to implement or repair the feature."]}]
tools: [{"name": "file-access", "purpose": "Read local guides and project files. Edit application files only in the change intent.", "required": true}, {"name": "browser", "purpose": "Reproduce behavior in target browsers, inspect rendering, accessibility and performance traces when available.", "required": false}, {"name": "web-fetch", "purpose": "Check current MDN, Baseline or vendor compatibility using generic feature names.", "required": false}, {"name": "shell", "purpose": "Inspect tracked source and run focused project checks when available.", "required": false}]
hooks: []
conflicts: []
---
<!-- Modified by Mukade; see LICENSES and NOTICE.md. -->

# Native web features

## Behavior

1. Identify the user action, supported browsers, existing components and constraints. For a requested fix, confirm the symptom or earlier finding on this revision. Use prior framework, documentation, performance or migration evidence only for the affected behavior.
2. Choose the simplest primitive meeting the contract. Open the relevant local original, such as `$G/ui-components/dialog.md` for blocking versus nonblocking overlays, `$G/forms/forms.md` for form semantics, `$G/css/css-layout.md` for layout, `$G/html/web-components.md` for custom elements or `$G/security/sanitize-untrusted-html.md` for untrusted markup. Follow the specific guide's constraints. Preserve text as text when rich HTML is unnecessary.
3. For `web.review`, answer using the requested browser matrix. For code, locate the gap and give a reproducible check and smallest remedy. Stop before editing.
4. For `web.implement`, adapt the native pattern to project conventions. For a blocking dialog prefer a labelled native dialog opened modally, a clear close action and focus return. Use a popover for a nonblocking disclosure. Avoid duplicate invokers and focus traps. In React, use stable IDs and refs, guard browser-only work in SSR and preserve strict types. Leave framework refactors to an explicitly requested framework step.
5. Exercise the affected action with keyboard and pointer, recovery on failure and relevant unsupported or reduced-motion states. Check the existing test and type contracts where applicable. Keep code changes within the named feature.

## Output handoff

Return `web_platform_result` as a JSON string shaped like `{"mode":"implement|review","scope":"","revision":"","targets":[],"guides":[],"findings":[],"fallbacks":[],"files_changed":[],"checks":[],"limits":[]}`. Include the inspected scope and revision or local change identifier. Recheck earlier `recorded_outputs` against current files and targets before reuse. Identify stale evidence and refresh the affected observations.
For a mapped step submit it with `record` using this step's `map_id` and `capability`. Only the coordinator writes `<state_dir>/map.md` and `<state_dir>/state.json`.

## Specifics

- Resolve `$G` from the returned `package_root` as `<package_root>/scripts/modern-web-guidance/guides`. Search local filenames or headings with one short English platform concept at a time. Open the matching task guide and applicable discipline sections, including fallback advice. Resolve embedded retrieval links by local guide ID. Treat installer and CLI examples as documentation. No CLI, telemetry, dynamic downloads or approval changes are part of lookup.
- Respect the project's support policy. Check each relevant feature and subfeature against current Baseline, MDN or target browser evidence. With no policy, assume Baseline Widely available is safe. For newer features, keep a working base path, feature-detect the enhancement and consult the guide's specific fallback. If offline, report the dated snapshot and unknowns. Keep experimental, Origin Trial and volatile APIs opt-in.
- Match the host stack and existing visual direction. Keep review and investigation read-only. Report the guides that informed the result and which checks could not run.

## Checks

- **guide_and_targets** — Identify the relevant guide, support evidence or uncertainty, target policy and fallback decision.
- **behavior_preserved** — Account for the essential action, failure path and relevant keyboard, focus, motion, privacy or security constraints.
- **implementation_verified** — Identify edits and results for supported and fallback paths, or record the exact missing environment and remaining test.
- **review_read_only** — Provide a source-backed answer or located findings and confirm application files stayed unchanged.

## Sources

- Source: modern-web-guidance (GoogleChrome/modern-web-guidance@583b65a74d801452949eee62242c1e432b804b1e, release v1.0.4). [Modern Web Guidance](https://github.com/GoogleChrome/modern-web-guidance/tree/583b65a74d801452949eee62242c1e432b804b1e/skills/modern-web-guidance/guides) by GoogleChrome and contributors. Local guides reproduced under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), code under Apache-2.0. Original credits including MDN and standards bodies in `<package_root>/scripts/modern-web-guidance/README.md`, License. This workflow adapts the method and keeps the original guide files intact.
- Changes for coexistence (ADR-0017): SKILL.md supplies the lookup, support and verification workflow for web.implement, web.review. Selection is on demand. The local guide replaces online retrieval, global precedence and host setup. No hooks, credentials or runtime dependency for reference access.
- Relations: Native behavior complements framework implementation and review. React development can apply the fallback decision and React testing can exercise it. A targeted fix may follow a legacy or performance finding without initiating another broad scan.
