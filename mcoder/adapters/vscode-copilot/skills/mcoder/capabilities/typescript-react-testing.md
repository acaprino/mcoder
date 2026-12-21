---
id: typescript-react-testing
role: typescript-react-testing
when: —
after: []
reads: ["ts_react_implementation", "ts_react_review_report", "ts_react_build_report", "web_platform_result", "web_performance", "web_modernization"]
outputs: ["ts_react_test_suite"]
checks: ["behavior_and_a11y_tested", "ts_react_tests_run", "ts_react_coverage_checked"]
intent_checks: {"ts-react.test-write": ["behavior_and_a11y_tested", "ts_react_tests_run", "ts_react_coverage_checked"], "ts-react.test-coverage": ["ts_react_tests_run", "ts_react_coverage_checked"]}
check_conditions: {"ts_react_tests_run": "The target workspace permits running local test commands and has dependencies installed.", "ts_react_coverage_checked": "Coverage tooling is configured or requested for the task."}
intents: [{"id": "ts-react.test-write", "description": "Design and write behavior-focused TypeScript and React unit, custom-hook, and component tests using TDD (RED-GREEN-REFACTOR), React Testing Library (role-first queries, userEvent, MSW, axe), Vitest, Jest, or the project's configured JS/TS runner.", "excludes": ["Implementing production TypeScript/React code without writing tests.", "Fixing broken bundler or compile failures.", "Read-only code review.", "Full multi-page browser E2E test suites (Playwright/Cypress).", "Non-JS/TS languages."]}, {"id": "ts-react.test-coverage", "description": "Configure Vitest/Jest coverage thresholds (utilities >=90%, hooks >=85%, presentational >=80%, containers >=70%) and audit TypeScript/React test coverage and RTL-vs-E2E boundaries.", "excludes": ["Implementing unrelated production features.", "Static code review without coverage analysis.", "Non-JS/TS languages."]}]
tools: [{"name": "filesystem-edit", "purpose": "Create or edit .test.ts/.test.tsx files, test-utils.tsx, MSW handlers, and vitest/jest configuration.", "required": true}, {"name": "shell-exec", "purpose": "Run vitest, jest, or the project's canonical npm test script when permitted by the workspace.", "required": false}]
hooks: []
conflicts: []
---
<!-- Modified by Mukade; see LICENSES and NOTICE.md. -->

# TypeScript & React Testing

Writes and verifies behavior-focused TypeScript and React tests with TDD, React Testing Library, MSW, and coverage targets.

## Behavior

If recorded, compare `web_platform_result`, `web_performance` or `web_modernization` with the current revision, files and browser policy. Discard stale findings and verify applicable ones. Derive regression cases for the documented browser behavior and retained fallbacks. Use a real browser for behavior the test DOM cannot expose. Distinguish missing coverage from a verified pass.

1. **Read context & originals:** inspect `package.json`, `vitest.config.*`/`jest.config.*`, existing tests, and any `ts_react_implementation`, `ts_react_review_report`, or `ts_react_build_report` in `recorded_outputs`. Open only the needed sections in `<package_root>/scripts/ecc/skills/react-testing/SKILL.source.md`, `<package_root>/scripts/ecc/commands/react-test.md`, `<package_root>/scripts/ecc/rules/react/testing.md`, `<package_root>/scripts/ecc/rules/typescript/testing.md`, and `<package_root>/scripts/ecc/rules/common/testing.md`.
2. **Respect runner & TDD cycle:** detect and follow the project's runner (Vitest for Vite-based projects, Jest for existing Jest setups, or `node --test` when used for pure TS logic); never mix RTL + Playwright CT in the same repo without clear lane separation. Follow RED (failing behavior test) -> GREEN (minimal passing code) -> REFACTOR and AAA structure with descriptive behavior names.
3. **Test behavior through accessible queries:** query top-down: `getByRole` -> `getByLabelText` -> `getByPlaceholderText` -> `getByText` -> `getByDisplayValue` -> `getByAltText`/`getByTitle` -> `getByTestId` (last resort only; never `container.querySelector`). Use `queryBy*` for absence, `findBy*` and `waitFor`/`waitForElementToBeRemoved` for async (never `setTimeout`), and `const user = userEvent.setup()` with `await` (prefer `userEvent` over `fireEvent`). Wrap providers once in `test-utils.tsx` (`renderWithProviders`, fresh `QueryClient` with `retry: false` outside wrapper closure). Test hooks via `renderHook` + `act`.
4. **Mock at network boundaries & check a11y:** mock HTTP with MSW (`setupServer`, `onUnhandledRequest: "error"`, `resetHandlers()` in `afterEach`, per-test `server.use(...)`). Add `axe` (`vitest-axe`/`jest-axe`) assertions for interactive components. Never mock React itself, assert on render counts, ignore `act()` warnings, share mutable state across tests, or snapshot rendered component DOM (reserve snapshots for pure serialization/config). Note when real layout, scrolling, drag-and-drop, or multi-page flows require Playwright instead of JSDOM.
5. **Coverage & execution:** target **>=90%** pure utilities, **>=85%** custom hooks, **>=80%** presentational components, **>=70%** container components, and **80%+** overall (`lines/functions/statements: 80`, `branches: 70`). Run `vitest run` / `jest` / `npm test` (and `--coverage`) when local execution is permitted; if missing a required test library in an environment permitting installs, announce in one line what is installed from npm and where (project devDependency) and verify it runs.

## Output handoff

Return `ts_react_test_suite` as JSON `{"test_files": ["..."], "setup_files": ["..."], "runner_result": {"runner": "vitest|jest|node", "passed": 0, "failed": 0, "deferred_to_ci": false}, "coverage": {"lines_pct": null, "branches_pct": null, "gaps": []}}`. Submit mapped steps via the coordinator's `step`/`record` command with `map_id` and `capability`, or run the returned `record --direct` line; never edit `<state_dir>/map.md` or `<state_dir>/state.json` directly.

## Checks

- **behavior_and_a11y_tested**: tests use accessible RTL queries (no `container.querySelector`), `userEvent.setup()`, async `findBy*`/`waitFor`, MSW with strict unhandled-request errors where network is involved, no React mocking or DOM component snapshots, and `axe` checks where applicable.
- **ts_react_tests_run**: configured test command executed cleanly (or failed only as expected in an explicit TDD RED step, or marked `not-applicable` when local runs are disallowed).
- **ts_react_coverage_checked**: coverage checked against layer thresholds (90%/85%/80%/70%) and gaps reported.

## Sources

- Source: ecc (`affaan-m/ecc`, release `v2.2.3`, commit `c05b2d6614f62f6db0047669aa4eefb223d478f9`): `skills/react-testing/SKILL.md`, `commands/react-test.md`, `rules/react/testing.md`, `rules/typescript/testing.md`, and `rules/common/testing.md`.
- Intents mapped: `ts-react.test-write`, `ts-react.test-coverage`.
- Coexistence (ADR-0017): dropped upstream `/react-test` slash command wrapper and `tdd-guide`/`e2e-runner` agent delegations so MCoder's coordinator handles routing; Playwright E2E skill deferred from MCoder 0.0.1.
- Relations: complementary with `typescript-react-development` (bidirectional via `reads`), `typescript-react-build-fix` (bidirectional via `reads`), and `typescript-react-review` (bidirectional via `reads`).

- Relations: optional evidence from the three web-platform capabilities informs this step without triggering browser work.
