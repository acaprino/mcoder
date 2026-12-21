---
id: web-platform-performance
role: web-platform-performance
when: —
after: []
reads: ["web_platform_result", "ts_react_implementation", "web_modernization"]
outputs: ["web_performance"]
checks: ["measurement_scope", "cause_traced", "diagnosis_read_only", "change_retested"]
intent_checks: {"web.diagnose": ["measurement_scope", "cause_traced", "diagnosis_read_only"], "web.optimize": ["measurement_scope", "cause_traced", "change_retested"]}
intents: [{"id": "web.diagnose", "description": "Diagnose slow paints, delayed taps, layout shifts, long tasks or poor browser and Core Web Vitals measurements. Give evidence and a retest plan without editing.", "excludes": ["React rerenders, server latency or bundle analysis alone.", "SEO ranking analysis and edits to improve performance."]}, {"id": "web.optimize", "description": "Improve measured web loading, responsiveness or visual stability in code and compare the affected path before and after.", "excludes": ["Diagnosis without edits, React-only rendering changes or build tuning."]}]
tools: [{"name": "file-access", "purpose": "Read local guides and project files. Edit application files only in the change intent.", "required": true}, {"name": "browser", "purpose": "Reproduce behavior in target browsers, inspect rendering, accessibility and performance traces when available.", "required": false}, {"name": "web-fetch", "purpose": "Check current MDN, Baseline or vendor compatibility using generic feature names.", "required": false}, {"name": "shell", "purpose": "Inspect tracked source and run focused project checks when available.", "required": false}]
hooks: []
conflicts: []
---
<!-- Modified by Mukade; see LICENSES and NOTICE.md. -->

# Web performance

## Behavior

1. Identify the route, interaction or element, build, device, cache, network and CPU conditions. Read `$G/performance/performance.md` for the relevant stage. Separate real-user distributions from lab traces. For field Core Web Vitals use the 75th percentile by device, with URL or origin scope and date range. A lab trace cannot prove a field improvement.
2. Reproduce the issue or inspect supplied measurements. Use earlier implementations or migrations to locate affected paths. For LCP identify the actual element and split response time, resource discovery delay, download and render delay. Inspect `$G/performance/optimize-image-priority.md` before changing a confirmed hero image. Avoid lazy loading it or prioritizing many images.
3. For INP identify the slow interaction and split input delay, processing and presentation. Read `$G/performance/identify-inp-causes.md` and trace blocking work, handlers and rendering. Choose `$G/performance/break-up-long-tasks.md` for splitting long work or `$G/performance/schedule-tasks-by-priority.md` for ordering it. For CLS inspect shift clusters without recent input, trace the cause upstream of moved elements and check reserved dimensions and font swaps with `$G/visual-design/visually-stable-font-fallbacks.md`.
4. For `web.diagnose` rank verified bottlenecks, state alternatives and missing data, give a retest recipe and stop. For `web.optimize` apply the smallest justified change, retest under comparable conditions, compare multiple runs when possible and check visual, accessibility and interaction regressions. Report uncertainty if measurements are unavailable. Keep estimated savings separate from observed deltas.

## Output handoff

Return `web_performance` as a JSON string shaped like `{"mode":"diagnose|optimize","scope":"","revision":"","conditions":{},"metrics":[],"evidence":[],"hypotheses":[],"files_changed":[],"retest":[],"limits":[]}`. Include the inspected scope and revision or local change identifier. Recheck earlier `recorded_outputs` against current files and targets before reuse. Identify stale evidence and refresh the affected observations.
For a mapped step submit it with `record` using this step's `map_id` and `capability`. Only the coordinator writes `<state_dir>/map.md` and `<state_dir>/state.json`.

## Specifics

- Resolve `$G` from the returned `package_root` as `<package_root>/scripts/modern-web-guidance/guides`. Search local filenames or headings with one short English platform concept at a time. Open the matching task guide and applicable discipline sections, including fallback advice. Resolve embedded retrieval links by local guide ID. Treat installer and CLI examples as documentation. No CLI, telemetry, dynamic downloads or approval changes are part of lookup.
- Respect the project's support policy. Check each relevant feature and subfeature against current Baseline, MDN or target browser evidence. With no policy, assume Baseline Widely available is safe. For newer features, keep a working base path, feature-detect the enhancement and consult the guide's specific fallback. If offline, report the dated snapshot and unknowns. Keep experimental, Origin Trial and volatile APIs opt-in.
- Match the host stack and existing visual direction. Keep review and investigation read-only. Report the guides that informed the result and which checks could not run.

## Checks

- **measurement_scope** — Report metric, source, route, device, unit and time or test conditions. Name any missing evidence.
- **cause_traced** — Link each change or recommendation to a measured phase or a clearly labelled hypothesis and verification step.
- **diagnosis_read_only** — Report findings and limits without app edits.
- **change_retested** — State files changed, comparable results and regressions, or why a comparison could not be made.

## Sources

- Source: modern-web-guidance (GoogleChrome/modern-web-guidance@583b65a74d801452949eee62242c1e432b804b1e, release v1.0.4). [Modern Web Guidance](https://github.com/GoogleChrome/modern-web-guidance/tree/583b65a74d801452949eee62242c1e432b804b1e/skills/modern-web-guidance/guides) by GoogleChrome and contributors. Local guides reproduced under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), code under Apache-2.0. Original credits including MDN and standards bodies in `<package_root>/scripts/modern-web-guidance/README.md`, License. This workflow adapts the method and keeps the original guide files intact.
- Changes for coexistence (ADR-0017): SKILL.md supplies the lookup, support and verification workflow for web.diagnose, web.optimize. Selection is on demand. The local guide replaces online retrieval, global precedence and host setup. No hooks, credentials or runtime dependency for reference access.
- Relations: Browser timing attribution complements ts-react.performance for framework bottlenecks and can direct web.implement to one primitive. Remeasure after an implementation or migration only when requested. A general SEO audit is separate.
