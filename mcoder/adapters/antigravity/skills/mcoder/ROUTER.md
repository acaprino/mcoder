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
| engineering-review | engineering-reviewer | — | — | code_review_findings, code_review_coverage | engineering.change-review, engineering.codebase-audit |
| engineering-debt | engineering-debt-reporter | — | — | shortcut_ledger | engineering.shortcut-ledger |
| engineering-guidance | engineering-method-guide | — | — | engineering_guidance | engineering.working-guidance, engineering.benchmark-evidence |
| test-gap-analysis | test-gap-analyst | — | — | test_gap_report | test-gap.assess, test-gap.per-test, test-gap.verify, test-gap.close |
| silent-failure-review | error-handling-reviewer | — | — | silent_failure_report | engineering.silent-failure-review |
| postgres-engineering | postgres-specialist | — | — | postgres_changes_or_findings | data.postgres |
| redis-engineering | redis-specialist | — | — | redis_changes_or_findings | data.redis |
| rabbitmq-engineering | rabbitmq-specialist | — | — | rabbitmq_changes_or_findings | rabbitmq.design, rabbitmq.diagnose, rabbitmq.tune, rabbitmq.upgrade |
| context7-docs | library-documentation | — | — | library_documentation | engineering.library-docs |
| task-to-pr | task-to-pr | — | — | pr_review_result | engineering.task-to-pr |
| web-platform-development | web-platform-development | — | — | web_platform_result | web.implement, web.review |
| web-platform-performance | web-platform-performance | — | — | web_performance | web.diagnose, web.optimize |
| web-platform-modernization | web-platform-modernization | — | — | web_modernization | web.legacy-audit, web.modernize |

## Harmonization record

- Source `ecc` (`affaan-m/ecc`, release `v2.2.3`, commit `c05b2d6614f62f6db0047669aa4eefb223d478f9`): 11 on-demand capabilities across three language tracks (`mcoder-python`, `mcoder-typescript-react`, `mcoder-rust`). Zero active hooks (`delivery.json`).
- Source `ponytail` (`DietrichGebert/ponytail`, release `v5.4.0`, commit `4b36f09c2754e7663f93afe1ee8b79b684e59356`, moved from MPilot on 2026-12-01): session guidance for all coding tasks including read-only reviews and dependency choices (`.agents/rules/ponytail.md` verbatim with `[MCoder]` coexistence lines for UI/design skills and sibling reply-style rules), `skills/ponytail/SKILL.md` enriching the three `*-development` capabilities, plus review, debt, guidance and the explicitly requested task-to-PR procedure under `mcoder-ponytail`.
- Coexistence (ADR-0017): `rules/{python,typescript,rust}/hooks.md` and `.agents/rules/ponytail.md` are `intake_only_paths`; `rules/react/hooks.md` ships because it defines React Hooks rules. `typescript-reviewer` and `react-reviewer` share `typescript-react-review` (`ts-react.review-ts` vs `ts-react.review-react`). Upstream slash commands, subagent personas, native mode toggles, band/UI, and cross-agent delegations are dropped.
- Links wired (all optional `reads`, zero forced `after` prerequisites so standalone, TDD, build-fix, review, and full delivery pipelines compose cleanly):
  - Within each language track: bidirectional `reads` between `*-development`, `*-testing`, `*-build-fix`, and `*-review`.
  - Cross-source (`ecc` ↔ `ponytail`): `engineering-review` reads `python_implementation`, `ts_react_implementation`, and `rust_implementation` when auditing recently written cross-stack code; `python-development`, `typescript-react-development`, and `rust-development` apply Ponytail's smallest-complete-change and `shortcut:` discipline while leaving language idioms to ECC.
- Boundary between reviews: single-language static/type/framework reviews belong to `python-review`, `typescript-react-review`, or `rust-review`; cross-stack diffs, lean/load/caller-trace reviews, and whole-repository audits belong to `engineering-review`.
- ADR-0041/0042 pass (2026-12-01): added explicit JSON output handoff shapes to all 14 capabilities, explicit `when` branches on multi-intent dev/review capabilities, trimmed intents >280 chars, and added `trigger-eval-cases.json`.

## Store integrations

- Test gap analysis complements language-specific testing and review. General engineering review can use a prior analysis as evidence about missing tests. Silent Failure Hunter covers an explicit error-handling review and can consume earlier review findings.
- PostgreSQL and Redis own their respective data and client contracts. Their findings inform code review and their outcomes inform complementary app implementation, when both are requested.
- Context7 documentation can be used directly, or upstream of database and language work when library or API evidence matters. The rest of the catalog has no forced prerequisite on it.

- Modern Web Guidance v1.0.4 adds native behavior, browser performance and project-wide legacy inspection. Each distinguishes read-only and change requests. A named feature stays with web-platform-development. A metric-led fix stays with web-platform-performance. A sweep stays with web-platform-modernization. Combine only explicitly requested outcomes.
- React owns hooks, types and rendering, including rerender performance. Browser APIs inside components remain native work. Share current evidence through optional reads before a framework implementation, test, or cross-stack review. Keep extension development, aesthetic choices and SEO diagnosis outside this entry.
- Messaging combines the RabbitMQ expert and production skill under one data specialist. Use matching Context7 and PostgreSQL evidence when available. Broker findings can feed Python, TypeScript, Rust or a cross-stack review. No client language, database or extra step is mandatory.
- Semantic review of the new cases distinguishes an unexplained backlog from a controlled prefetch comparison, and a known RabbitMQ delivery issue from Kafka or chat. Client coding follows design only when requested. These decisions are separate from mechanical validation.
