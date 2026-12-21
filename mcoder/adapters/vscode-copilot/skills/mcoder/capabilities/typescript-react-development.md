---
id: typescript-react-development
role: typescript-react-engineering
when: —
after: []
reads: ["ts_react_review_report", "ts_react_test_suite", "ts_react_build_report", "library_documentation", "postgres_changes_or_findings", "redis_changes_or_findings", "rabbitmq_changes_or_findings", "code_review_findings", "silent_failure_report", "web_platform_result", "web_performance", "web_modernization"]
outputs: ["ts_react_implementation"]
checks: ["types_and_hooks_sound", "ts_react_security_clean", "perf_hotspots_addressed", "vite_config_sound", "typecheck_and_lint_run"]
intent_checks: {"ts-react.implement": ["types_and_hooks_sound", "ts_react_security_clean", "typecheck_and_lint_run"], "ts-react.performance": ["perf_hotspots_addressed", "types_and_hooks_sound", "typecheck_and_lint_run"], "ts-react.vite-config": ["vite_config_sound", "typecheck_and_lint_run"]}
check_conditions: {"ts_react_security_clean": "The changed TypeScript or React code handles user inputs, URLs, raw HTML, auth/sessions, Server Actions, env vars, or filesystem/process operations.", "typecheck_and_lint_run": "The workspace allows local Node/TypeScript checks and has dependencies installed."}
intents: [{"id": "ts-react.implement", "description": "Design, implement, or refactor TypeScript/JavaScript modules and React 18/19 components, hooks, state flows, forms, and boundaries using strict types, immutability, Rules of Hooks, accessible composition, and security hygiene.", "excludes": ["Writing or expanding Vitest/Jest/RTL test suites alone without changing production code.", "Diagnosing and fixing broken React/bundler compilation or hydration errors.", "Read-only TypeScript or React code review without modifying code.", "Pure Vite bundler configuration unrelated to application code.", "Non-JS/TS languages.", "Native browser behavior or fallback work alone, including within a framework, belongs to web.implement."]}, {"id": "ts-react.performance", "description": "Optimize React and TypeScript runtime or bundle performance across waterfalls, barrel imports, server/client fetching, re-renders, virtualization, rendering, and JS hot paths. Starts also from the symptom: a screen that lags or re-renders on every keystroke, long lists that stutter, a slow first load or a bundle that grew.", "excludes": ["Initial feature implementation unrelated to performance optimization.", "Read-only review without applying optimizations.", "Non-JS/TS languages.", "Browser metric attribution and platform-only improvements belong to web.diagnose or web.optimize."]}, {"id": "ts-react.vite-config", "description": "Configure or optimize Vite (vite.config.ts/js), plugins, env variables, dev proxy, manualChunks, optimizeDeps, library mode, SSR externals, HMR, and container/monorepo dev settings.", "excludes": ["Implementing React business components or state logic.", "Fixing broken JSX/TSX compile or hydration failures.", "Non-Vite bundlers unless migrating to Vite."]}]
tools: [{"name": "filesystem-edit", "purpose": "Read and edit TypeScript, JSX/TSX, tsconfig.json, and vite.config files in the target workspace.", "required": true}, {"name": "shell-exec", "purpose": "Run typecheck (tsc --noEmit), eslint, prettier, or vite diagnostics when permitted by the target workspace.", "required": false}]
hooks: []
conflicts: []
---
<!-- Modified by Mukade; see LICENSES and NOTICE.md. -->

# TypeScript, React & Vite Development

Designs, implements, optimizes, and configures strict TypeScript, React 18/19 components/hooks, and Vite builds.

## Behavior

If recorded, compare `web_platform_result`, `web_performance` or `web_modernization` with the current revision, files and browser policy. Discard stale findings and verify applicable ones. Use browser findings for requested component changes and measured browser phases for framework optimization. Preserve the native fallback and type the browser boundary. Keep Vite-only work independent.

For a requested fix, reuse relevant code_review_findings and silent_failure_report from this revision. Confirm the failure in the current code, preserve the agreed scope and link the regression test to that finding. A report alone gives no authority to edit.

When relevant outputs are present, use the verified library API or database, broker or client contract from recorded_outputs to guide this implementation.

1. **Read context & originals:** inspect target files, `package.json`, `tsconfig.json`, `vite.config.*`, any design-system constraints in the project, and prior `ts_react_review_report`, `ts_react_test_suite`, or `ts_react_build_report` in `recorded_outputs`. Open only the needed sections:
   - When `ts-react.implement` → `<package_root>/scripts/ecc/skills/coding-standards/SKILL.source.md`, `react-patterns/SKILL.source.md`, `rules/typescript/{coding-style,patterns,security}.md`, `rules/react/{coding-style,hooks,patterns,security}.md`, and `rules/common/{coding-style,patterns,security}.md`.
   - When `ts-react.performance` → `<package_root>/scripts/ecc/skills/react-performance/SKILL.source.md` (8 priority tiers) plus relevant `rules/react/patterns.md`.
   - When `ts-react.vite-config` → `<package_root>/scripts/ecc/skills/vite-patterns/SKILL.source.md`.
   - Across code edits, also apply Ponytail's smallest-complete-change and caller-tracing discipline (`<package_root>/scripts/ponytail/SKILL.source.md`), marking deliberate limits with `shortcut: <limit>, <when to upgrade>` while letting active UI/design skills govern interface craft.
2. **TypeScript discipline:** annotate exported/public APIs; use `unknown` + narrowing instead of `any`; prefer string literal unions over `enum`, `const`/`let` over `var`, strict equality `===`, immutable spread/copy updates, `Promise.all` for independent async work, Zod schema validation at boundaries, and structured logging (no `console.log`). Keep functions `< 50` lines, nesting `<= 4`, files focused (`200-400` typical, `800` soft ceiling).
3. **React 18/19 composition & hooks:** render is pure (derive values during render, never via `useEffect`); keep hooks top-level and prefixed `use*`; clean up every effect (`AbortController`, timers, listeners); use functional updaters `setX(prev => ...)`; prefer local state -> lifted state -> Context (low-frequency only) -> external store (`useSyncExternalStore`) / server-state lib (TanStack Query/SWR/RSC); pair `<Suspense>` with `<ErrorBoundary>`; use React 19 `ref` prop, `useActionState`, `useOptimistic`, `useTransition`, `use()` where targeting React 19+; never use index `key` on dynamic lists, class components in new code, or components defined inside components. Respect any host project design-system rule forbidding custom CSS/classes.
4. **Performance & security:** for `ts-react.performance`, apply the 8 priority tiers in `react-performance/SKILL.source.md` (parallelize waterfalls, avoid barrel imports, dynamic/conditional imports, server `React.cache`/minimal RSC props, SWR/TanStack Query & passive scroll listeners, avoid over-memoization and demote manual memo under React Compiler, virtualize `50+` complex rows, `<Activity>`, `Map`/`Set` lookups). Enforce security: no unsanitized `dangerouslySetInnerHTML`, validate URL schemes (`http:`/`https:`/`mailto:`), `rel="noopener noreferrer"` on `target="_blank"`, authenticate/validate every `"use server"` action, never expose secrets via `VITE_*`/`NEXT_PUBLIC_*` or `localStorage`.
5. **Vite config & checks:** for `ts-react.vite-config`, use `defineConfig`, explicit `loadEnv(mode, root, ['VITE_'])` (never `''`), `vite-plugin-checker` or CI `tsc --noEmit` (since `vite build` does not type-check), `vite-tsconfig-paths`, `build.sourcemap: false` in prod, `manualChunks` object grouping, `optimizeDeps.include` for CJS deps, and externalized peer deps + `vite-plugin-dts` in `build.lib`. Run canonical `npm run typecheck` / `tsc --noEmit` and `eslint` when local execution is permitted by the project.

## Output handoff

Return `ts_react_implementation` as JSON `{"files_changed": ["..."], "decisions": ["..."], "checks": {"typecheck": "pass|fail|not-run", "eslint": "pass|fail|not-run"}, "skipped_or_risk": "..."}`. Submit mapped steps via the coordinator's `step`/`record` command with `map_id` and `capability`, or run the returned `record --direct` command; never edit `<state_dir>/map.md` or `<state_dir>/state.json` directly.

## Checks

- **types_and_hooks_sound**: strict TypeScript (no unjustified `any` or `console.log`), immutable updates, valid Rules of Hooks, pure derived values, effect cleanups, stable list keys, and accessible semantic markup.
- **ts_react_security_clean**: boundary validation, safe HTML/URL handling, `noopener noreferrer`, authenticated Server Actions, and zero secrets in client bundles or `localStorage`.
- **perf_hotspots_addressed**: waterfalls, barrel imports, re-render cascades, and rendering/JS hotspots addressed according to priority without premature memoization.
- **vite_config_sound**: safe `loadEnv` prefix, prod sourcemap hygiene, externalized library peer deps, and type-check coverage outside `vite build`.
- **typecheck_and_lint_run**: project typecheck and lint executed and reported (or marked `not-applicable` with reason when workspace policy defers builds to CI).

## Sources

- Source: ecc (`affaan-m/ecc`, release `v2.2.3`, commit `c05b2d6614f62f6db0047669aa4eefb223d478f9`): `skills/coding-standards/SKILL.md`, `skills/react-patterns/SKILL.md`, `skills/react-performance/SKILL.md` (adapted from Vercel Labs `react-best-practices` v1.0.0, MIT, copyright Vercel Engineering), `skills/vite-patterns/SKILL.md`, `rules/typescript/{coding-style,patterns,security}.md`, `rules/react/{coding-style,hooks,patterns,security}.md`, `rules/common/{coding-style,patterns,security}.md`, and the prettier/`tsc`/`console.log` guidance of `rules/typescript/hooks.md` (intake-only); enriched by ponytail (`DietrichGebert/ponytail@4b36f09c`, release `v5.4.0`, MIT) `skills/ponytail/SKILL.md` packaged as `<package_root>/scripts/ponytail/SKILL.source.md`.
- Intents mapped: `ts-react.implement`, `ts-react.performance`, `ts-react.vite-config`.
- Coexistence (ADR-0017): dropped Claude-only `~/.claude/settings.json` hook wiring from `rules/typescript/hooks.md` and `security-reviewer` delegation from `rules/typescript/security.md`/`rules/react/security.md`; `rules/react/hooks.md` is packaged because it specifies React Hooks rules, not harness hooks; upstream `hooks/hooks.json` is outside `selected_paths` (uninspected).
- Relations: complementary with `typescript-react-testing` (bidirectional via `reads`), `typescript-react-build-fix` (bidirectional via `reads`), and `typescript-react-review` (bidirectional via `reads`); feeds `engineering-review` via optional `reads` on cross-stack audits and `engineering-debt` via `shortcut:` markers; beside `python-*` and `rust-*` (distinct language tracks).

- Relations: optional evidence from the three web-platform capabilities informs this step without triggering browser work.
- Relations: use recorded RabbitMQ delivery and failure constraints from rabbitmq-engineering for affected client code. Verify them against this task without requiring broker work for unrelated code.
