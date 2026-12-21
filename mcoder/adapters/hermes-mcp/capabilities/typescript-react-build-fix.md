---
id: typescript-react-build-fix
role: typescript-react-build-fix
when: —
after: []
reads: ["ts_react_implementation", "ts_react_test_suite", "ts_react_review_report"]
outputs: ["ts_react_build_report"]
checks: ["surgical_build_fixes", "build_reverified"]
check_conditions: {"build_reverified": "The workspace permits running local build and typecheck commands."}
intents: [{"id": "ts-react.build-fix", "description": "Diagnose and surgically fix failing React, JSX/TSX, TypeScript, Vite, webpack, Next.js, CRA, Parcel, esbuild, Rsbuild, or Bun builds, dependency/duplicate-React errors, RSC boundary failures, and hydration mismatches. Starts also from the symptom: the build or dev server stops with errors, or the page logs hydration mismatches or duplicate-React errors.", "excludes": ["Implementing new features or broad refactoring.", "Read-only code review without fixing build failures.", "Writing new test suites.", "Non-JS/TS builds."]}]
tools: [{"name": "filesystem-edit", "purpose": "Apply minimal fixes to TSX/TS files, tsconfig.json, package.json, and bundler configuration.", "required": true}, {"name": "shell-exec", "purpose": "Run project build, non-emitting typecheck (npx --no-install tsc --noEmit), npm ls react, and tests when permitted.", "required": false}]
hooks: []
conflicts: []
---
<!-- Modified by Mukade; see LICENSES and NOTICE.md. -->

# TypeScript & React Build Resolver

Diagnoses and fixes React, JSX/TSX, bundler, dependency, and hydration failures with minimal, surgical changes.

## Behavior

1. **Detect build system & capture errors:** read `<package_root>/scripts/ecc/agents/react-build-resolver.md`, `<package_root>/scripts/ecc/commands/react-build.md`, and (for Vite issues) `<package_root>/scripts/ecc/skills/vite-patterns/SKILL.source.md`. Detect the bundler (`next.config.*`, `vite.config.*`, `rsbuild.config.*`, `react-scripts`, `webpack.config.*`, `.parcelrc`, `bunfig.toml`) and check `package.json` scripts and `tsconfig.json`. Capture full build/typecheck error output (from local execution where permitted, or from CI logs supplied by the user when local builds are forbidden).
2. **Diagnose by layer:** classify each failure into compile/TSX (`jsx: react-jsx`, missing `@types/react`, `moduleResolution: bundler`, `vite-tsconfig-paths`, default vs named export), bundler config (`@vitejs/plugin-react`, `optimizeDeps.include`, webpack loaders, stale `node_modules/.vite`), runtime/deps (`npm ls react` duplicate React copies -> `overrides`/`resolutions`, matching `react`/`react-dom` major), RSC boundary (`"use client"`, server-only imports in client files, functions passed to client), or hydration mismatch (`Date.now()`/`Math.random()`/`window`/invalid HTML nesting).
3. **Fix incrementally & surgically:** fix in priority order — compile errors first, hydration errors second, bundler config third — one error at a time, re-running build and `npx --no-install tsc --noEmit` after each fix (where local runs are permitted) and running tests once green. Never disable type-checking or lint rules, never add `// @ts-ignore` without inline justification and a TODO, never refactor unrelated code, and never paper over architectural defects (e.g., DB client imported in a Client Component).
4. **Respect stop conditions:** stop and report immediately if the same error persists after **3 fix attempts**, a fix introduces more errors than it resolves, an architectural redesign (e.g., RSC boundary) is required, or the bundler no longer supports the installed React major.
5. **Report clearly:** list each `[FIXED]` file/error/fix and conclude with `Build Status: SUCCESS/FAILED | Errors Fixed: N | Files Modified: <list>` (or `Blocked by: <reason>`).

## Output handoff

Return `ts_react_build_report` as JSON `{"build_system": "...", "status": "SUCCESS|FAILED", "errors_fixed": [{"file": "...", "error": "...", "fix": "..."}], "files_modified": ["..."], "blockers": []}`. Submit mapped steps via the coordinator's `step`/`record` command with `map_id` and `capability`, or run the returned `record --direct` line; never edit `<state_dir>/map.md` or `<state_dir>/state.json` directly.

## Checks

- **surgical_build_fixes**: fixes are minimal root-cause changes with no disabled lint/typecheck rules, no unjustified `@ts-ignore`, and strict adherence to the 3-attempt stop rule.
- **build_reverified**: build and non-emitting typecheck were re-run after each fix (or marked `not-applicable` with CI verification note when workspace policy forbids local compilation) and final status was reported.

## Sources

- Source: ecc (`affaan-m/ecc`, release `v2.2.3`, commit `c05b2d6614f62f6db0047669aa4eefb223d478f9`): `agents/react-build-resolver.md`, `commands/react-build.md`, and Vite troubleshooting sections of `skills/vite-patterns/SKILL.md`.
- Intents mapped: `ts-react.build-fix`.
- Coexistence (ADR-0017): dropped upstream `/react-build` slash command wrapper, subagent frontmatter (`model: sonnet`, `MUST BE USED`), Prompt Defense Baseline boilerplate, and `/build-fix`/`verification-loop` delegations so MCoder's coordinator handles routing.
- Relations: complementary with `typescript-react-development`, `typescript-react-testing`, and `typescript-react-review` (all bidirectional via `reads`).
