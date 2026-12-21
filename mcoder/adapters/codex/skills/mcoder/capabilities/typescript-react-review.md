---
id: typescript-react-review
role: typescript-react-review
when: —
after: []
reads: ["ts_react_implementation", "ts_react_test_suite", "ts_react_build_report"]
outputs: ["ts_react_review_report"]
checks: ["scope_and_diagnostics_checked", "ts_lane_audited", "react_lane_audited", "ts_react_verdict_stated"]
intent_checks: {"ts-react.review-ts": ["scope_and_diagnostics_checked", "ts_lane_audited", "ts_react_verdict_stated"], "ts-react.review-react": ["scope_and_diagnostics_checked", "ts_lane_audited", "react_lane_audited", "ts_react_verdict_stated"]}
check_conditions: {"scope_and_diagnostics_checked": "The workspace is a local Git/Node project where diff and/or lint/typecheck diagnostics can run."}
intents: [{"id": "ts-react.review-ts", "description": "Perform a read-only TypeScript/JavaScript code review (pure .ts/.js/Node changes with no React JSX/imports) covering security, type safety, async correctness, error handling, Node.js specifics, and idioms, with an approval verdict.", "excludes": ["Reviewing React JSX/TSX components or hooks (use ts-react.review-react instead).", "Cross-stack diff reviews or whole-repository Ponytail audits (use engineering-review).", "Editing or refactoring code directly.", "Writing new tests.", "Non-JS/TS code."]}, {"id": "ts-react.review-react", "description": "Perform a read-only React and TypeScript review of .tsx/.jsx or hook changes across both lanes: TS/JS fundamentals plus React hooks, security, RSC boundaries, accessibility, render performance, forms, and composition, with a verdict.", "excludes": ["Pure TypeScript/Node changes with no React code (use ts-react.review-ts instead).", "Cross-stack diff reviews or whole-repository Ponytail audits (use engineering-review).", "Editing or refactoring code directly.", "Writing new tests.", "Non-JS/TS code."]}]
tools: [{"name": "filesystem-read", "purpose": "Inspect modified .ts/.tsx/.js/.jsx files, tsconfig.json, package.json, and lint config without editing code.", "required": true}, {"name": "shell-exec", "purpose": "Run git diff, PR metadata checks, typecheck, eslint, prettier --check, and npm audit when permitted.", "required": false}]
hooks: []
conflicts: []
---
<!-- Modified by Mukade; see LICENSES and NOTICE.md. -->

# TypeScript & React Review

Audits TypeScript/JavaScript and React code in read-only mode across non-overlapping TS and React lanes with an explicit verdict.

## Behavior

1. **Establish scope & readiness:** never hardcode `main` for PRs — use the PR base branch (`gh pr view --json baseRefName`) or branch merge-base; for local review inspect `git diff --staged` then `git diff` (or `git show --patch HEAD` on single-commit repos). For PRs, check merge readiness (`mergeStateStatus`, `statusCheckRollup`) and stop if checks fail or merge conflicts exist (or state explicitly if unavailable). Open needed sections in `<package_root>/scripts/ecc/agents/typescript-reviewer.md`, `<package_root>/scripts/ecc/agents/react-reviewer.md`, `<package_root>/scripts/ecc/commands/react-review.md`, and `<package_root>/scripts/ecc/rules/{typescript,react}/`. Do not modify files during review.
2. **Run diagnostics (when permitted):** run the project's canonical typecheck (`npm run typecheck --if-present` or `tsc --noEmit -p <relevant-tsconfig>`, skipping cleanly for JS-only repos), `eslint` (for `ts-react.review-react`, verify `eslint-plugin-react-hooks` `rules-of-hooks`/`exhaustive-deps` and `jsx-a11y` are configured — flag absence as a HIGH config issue), `prettier --check .`, and `npm audit`. If local build/lint execution is restricted by project policy, state that explicitly and proceed with static source review.
3. **Audit TypeScript/JS lane (both intents):**
   - **CRITICAL:** `eval`/`new Function`, XSS (`innerHTML`/`document.write`), SQL/NoSQL injection, path traversal, hardcoded secrets, prototype pollution, unsafe `child_process`.
   - **HIGH:** unjustified `any`, unsafe `!` / `as` casts, weakened `tsconfig` strictness, unhandled/floating promises, `forEach(async)`, sequential independent `await`s, swallowed `catch`, unguarded `JSON.parse`, throwing non-`Error`, mutable shared state, `var`, `==`, sync `fs` in handlers, missing boundary schema validation, unvalidated `process.env`, mixed `require()` in ESM.
   - **MEDIUM:** `console.log` in prod, magic numbers, deep `?.` without `??`, naming, N+1 queries, large non-tree-shakeable imports.
4. **Audit React lane (`ts-react.review-react`):**
   - **CRITICAL:** unsanitized `dangerouslySetInnerHTML`, unsafe `href`/`src` URL schemes (`javascript:`/`data:`), unvalidated `"use server"` actions, secrets in `VITE_*`/`NEXT_PUBLIC_*`/`REACT_APP_*`, session tokens in `localStorage`/`sessionStorage`, conditional/out-of-component hooks, direct state mutation.
   - **HIGH:** missing hook deps or unjustified `exhaustive-deps` disables, `useEffect` for derived state, missing effect cleanup (`AbortController`/timers), stale closures, non-`use*` custom hooks, RSC boundary leaks/missing auth, accessibility (`<div onClick>`, unlabeled inputs, missing `alt`, `target="_blank"` without `rel="noopener noreferrer"`, ARIA misuse, skipped headings, color-only errors), `key={index}` in dynamic lists, duplicated state, effect chains, prop-init state without `key`.
   - **MEDIUM:** over-memoization, inline objects/fns to `React.memo`, heavy unmemoized render work, route-root-only Suspense, unvirtualized `50+` lists, high-frequency Context, non-semantic forms, prop drilling `>3` levels, components `>200` lines, new class components.
5. **Emit findings & verdict:** format each finding as `[SEVERITY] title`, `File: path:line`, `Issue`, `Why`, `Fix`. End with counts and verdict: **PASS: Approve** (no CRITICAL/HIGH), **WARNING** (MEDIUM only), or **FAIL: Block** (CRITICAL or HIGH found).

## Output handoff

Return `ts_react_review_report` as JSON `{"files_reviewed": ["..."], "lanes": ["ts", "react"], "diagnostics": {"typecheck": "...", "eslint": "...", "prettier": "..."}, "findings": [{"severity": "CRITICAL|HIGH|MEDIUM", "file": "path:line", "title": "...", "issue": "...", "fix": "..."}], "counts": {"critical": 0, "high": 0, "medium": 0}, "verdict": "PASS|WARNING|FAIL"}`. Submit mapped steps via the coordinator's `step`/`record` command with `map_id` and `capability`, or run the returned `record --direct` line; never edit `<state_dir>/map.md` or `<state_dir>/state.json` directly.

## Checks

- **scope_and_diagnostics_checked**: diff scope and PR readiness checked without hardcoding `main`, and canonical typecheck/eslint/prettier/audit results reported (or CI deferral noted).
- **ts_lane_audited**: TypeScript/JS security, type safety, async, error handling, idioms, and Node specifics audited read-only in `[SEVERITY]` format.
- **react_lane_audited**: React security, Rules of Hooks, dependencies/cleanups, RSC boundaries, a11y, state/render performance, forms, and composition audited read-only in `[SEVERITY]` format.
- **ts_react_verdict_stated**: explicit CRITICAL/HIGH/MEDIUM counts and PASS/WARNING/FAIL verdict stated.

## Sources

- Source: ecc (`affaan-m/ecc`, release `v2.2.3`, commit `c05b2d6614f62f6db0047669aa4eefb223d478f9`): `agents/typescript-reviewer.md`, `agents/react-reviewer.md`, `commands/react-review.md`, plus `rules/typescript/{coding-style,patterns,security}.md`, `rules/react/{coding-style,hooks,patterns,security}.md`, `skills/react-patterns/SKILL.md`, `skills/react-performance/SKILL.md`, and the `console.log` audit from `rules/typescript/hooks.md` (intake-only).
- Intents mapped: `ts-react.review-ts`, `ts-react.review-react`.
- Coexistence (ADR-0017): merged `typescript-reviewer` and `react-reviewer` into one read-only review capability with two intent-scoped lanes (`ts-react.review-ts` and `ts-react.review-react`) reflecting ECC's own non-overlapping lane contract; dropped `/react-review` command wrapper, subagent frontmatter, Prompt Defense Baseline boilerplate, and `/code-review`/`security-reviewer` delegations.
- Relations: complementary with `typescript-react-development`, `typescript-react-testing`, and `typescript-react-build-fix` (all bidirectional via `reads`); beside `engineering-review` (this owns TS/React static/hook/a11y/RSC reviews; `engineering-review` owns cross-stack lean/load reviews and whole-repo audits).
