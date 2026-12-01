# MCoder router

Programming specialist catalog for MCoder. One row per capability; the host AI classifies requests by meaning using `prompts/classify.md` and submits explicit capability/intent selections (`status`: `selected`, `no_match`, or `needs_clarification`). Python validates task, stack, and catalog bindings, expands declared prerequisites, and manages step evidence; it never classifies text or falls back by row order.

| id | role | when | after | outputs | intents |
|---|---|---|---|---|---|
| python-development | python-engineering | — | — | python_implementation | python.implement, python.refactor, python.tooling-setup |
| python-testing | python-testing | — | — | python_test_suite | python.test-write, python.test-coverage |
| python-review | python-review | — | — | python_review_report | python.review |
| typescript-react-development | typescript-react-engineering | — | — | ts_react_implementation | ts-react.implement, ts-react.performance, ts-react.vite-config |
| typescript-react-testing | typescript-react-testing | — | — | ts_react_test_suite | ts-react.test-write, ts-react.test-coverage |
| typescript-react-build-fix | typescript-react-build-fix | — | — | ts_react_build_report | ts-react.build-fix |
| typescript-react-review | typescript-react-review | — | — | ts_react_review_report | ts-react.review-ts, ts-react.review-react |
| rust-development | rust-engineering | — | — | rust_implementation | rust.implement, rust.refactor |
| rust-testing | rust-testing | — | — | rust_test_suite | rust.test-write, rust.test-coverage |
| rust-build-fix | rust-build-fix | — | — | rust_build_report | rust.build-fix |
| rust-review | rust-review | — | — | rust_review_report | rust.review |

## Harmonization record

- Source `ecc` (`affaan-m/ecc`, release `v2.2.3`, commit `c05b2d6614f62f6db0047669aa4eefb223d478f9`): 11 on-demand capabilities across three language tracks (`mcoder-python`, `mcoder-typescript-react`, `mcoder-rust`). All remain on demand with zero `always_on` session text and zero active hooks (`delivery.json`).
- Coexistence (ADR-0017): `rules/{python,typescript,rust}/hooks.md` are `intake_only_paths` (actionable lint/typecheck/`print()`/`console.log` checks kept; Claude-only `~/.claude/settings.json` hook notes dropped); `rules/react/hooks.md` ships because it defines React Hooks rules, not harness hooks. `typescript-reviewer` and `react-reviewer` are unified in `typescript-react-review` with two intent-scoped lanes (`ts-react.review-ts` vs `ts-react.review-react`) matching ECC's non-overlapping boundary. Upstream slash commands, subagent personas, and cross-agent delegations are dropped.
- Links wired within each language track (bidirectional optional data flow via `reads`, zero forced `after` prerequisites so standalone, TDD, build-fix, and full delivery pipelines compose cleanly; cost: extra step only when requested):
  - `python-{development,testing,review}`: complementary via `python_implementation`, `python_test_suite`, `python_review_report`.
  - `typescript-react-{development,testing,build-fix,review}`: complementary via `ts_react_implementation`, `ts_react_test_suite`, `ts_react_build_report`, `ts_react_review_report`.
  - `rust-{development,testing,build-fix,review}`: complementary via `rust_implementation`, `rust_test_suite`, `rust_build_report`, `rust_review_report`.
- Cross-track relations: Python, TypeScript/React/Vite, and Rust tracks sit beside each other with distinct outputs and can be combined sequentially in polyglot tasks (e.g., Rust backend/Tauri + React/TypeScript UI).
- LLM scenario review (separate from mechanical validation): verified single-track, TDD, surgical build-fix, TS-only vs React review, polyglot Rust+React, non-catalog `no_match` (Go), and ambiguous `needs_clarification` paths.
