---
id: rust-testing
role: rust-testing
when: —
after: []
reads: ["rust_implementation", "rust_review_report", "rust_build_report"]
outputs: ["rust_test_suite"]
checks: ["rust_tests_idiomatic", "cargo_test_run", "rust_coverage_measured"]
intent_checks: {"rust.test-write": ["rust_tests_idiomatic", "cargo_test_run", "rust_coverage_measured"], "rust.test-coverage": ["cargo_test_run", "rust_coverage_measured"]}
check_conditions: {"cargo_test_run": "The target workspace permits running local cargo test commands.", "rust_coverage_measured": "cargo-llvm-cov is available or installable and coverage is requested in an environment permitting local cargo runs."}
intents: [{"id": "rust.test-write", "description": "Design and write Rust unit (#[cfg(test)]), integration (tests/), async (#[tokio::test]), parameterized (rstest), property-based (proptest), trait-mock (mockall), doc tests, or Criterion benchmarks following TDD RED-GREEN-REFACTOR.", "excludes": ["Implementing production Rust modules without writing tests.", "Fixing broken cargo compilation errors.", "Read-only Rust code review.", "Non-Rust test frameworks."]}, {"id": "rust.test-coverage", "description": "Measure and enforce Rust test coverage with cargo-llvm-cov against targets (100% critical business logic, 90%+ public API, 80%+ general code, excluding generated/FFI bindings) and configure CI coverage checks.", "excludes": ["Implementing unrelated production Rust features.", "Static Rust code review without coverage work.", "Non-Rust languages."]}]
tools: [{"name": "filesystem-edit", "purpose": "Create or edit #[cfg(test)] unit modules, tests/*.rs integration suites, benches/*.rs Criterion benchmarks, and Cargo.toml dev-dependencies.", "required": true}, {"name": "shell-exec", "purpose": "Run cargo test and cargo llvm-cov when local cargo execution is permitted by the target workspace.", "required": false}]
hooks: []
conflicts: []
---
<!-- Modified by Mukade; see LICENSES and NOTICE.md. -->

# Rust Testing

Writes and verifies Rust unit, integration, async, parameterized, property-based, and doc tests with TDD and `cargo-llvm-cov` coverage.

## Behavior

1. **Read context & originals:** inspect `Cargo.toml`, existing `#[cfg(test)]` modules, `tests/`, `benches/`, and any `rust_implementation`, `rust_review_report`, or `rust_build_report` in `recorded_outputs`. Open only the needed sections in `<package_root>/scripts/ecc/skills/rust-testing/SKILL.source.md`, `<package_root>/scripts/ecc/commands/rust-test.md`, `<package_root>/scripts/ecc/rules/rust/testing.md`, and `<package_root>/scripts/ecc/rules/common/testing.md`.
2. **Follow TDD & test organization:** for new behavior or bug fixes, scaffold signatures with `todo!()` in RED, write failing behavior tests first, confirm they fail for the right reason, implement minimally in GREEN, then refactor. Place unit tests inside `#[cfg(test)] mod tests` in the source file, integration tests under `tests/` (shared helpers in `tests/common/mod.rs`), executable examples in doc tests (`/// # Examples`), and performance benchmarks in `benches/` with Criterion (`harness = false`, `black_box`).
3. **Apply idiomatic Rust test patterns:** use descriptive scenario names (`rejects_order_when_insufficient_stock`), `assert_eq!`/`assert_ne!` over bare `assert!` for clearer diagnostics, `?` in `Result`-returning tests, `matches!` for error variants, and `Result::is_err()` over `#[should_panic]` for recoverable errors. Use `rstest` (`#[rstest]`, `#[case]`, `#[fixture]`) for parameterization, `proptest` (`proptest!`, custom strategies) for property-based invariants, `mockall` (`#[automock]` or `mockall::mock!` in `#[cfg(test)]`) for trait boundaries (preferring integration tests over over-mocking), and `#[tokio::test]` + `tokio::time::timeout`/`pause()` for async tests — never `sleep()` or shared mutable state.
4. **Coverage targets & CI:** enforce **100%** critical business logic, **90%+** public API, **80%+** general code (`cargo llvm-cov --fail-under-lines 80`), excluding generated code and FFI bindings. Include `cargo fmt --check`, `cargo clippy -- -D warnings`, `cargo test`, and `cargo llvm-cov --fail-under-lines 80` when configuring CI.
5. **Execute or defer cleanly:** run `cargo test` (`--lib`, `--test <name>`, `--doc`, `--no-fail-fast`) and `cargo llvm-cov` when local `cargo` execution is permitted (if `cargo-llvm-cov` is missing and needed locally, announce installing from crates.io via `cargo install cargo-llvm-cov` in one line and verify). If the workspace policy forbids local `cargo` builds, write complete tests and state clearly that execution waits for CI.

## Output handoff

Return `rust_test_suite` as JSON `{"test_files": ["..."], "dev_dependencies": ["..."], "cargo_test": {"status": "pass|fail|deferred-to-ci", "passed": 0, "failed": 0}, "coverage_pct": null}`. Submit mapped steps via the coordinator's `step`/`record` command with `map_id` and `capability`, or run the returned `record --direct` line; never edit `<state_dir>/map.md` or `<state_dir>/state.json` directly.

## Checks

- **rust_tests_idiomatic**: tests follow TDD/AAA behavior testing with descriptive names, `assert_eq!`, `?` on `Result` tests, `Result::is_err()` over `#[should_panic]` for recoverable errors, no `sleep()`, and isolated state.
- **cargo_test_run**: `cargo test` executed cleanly (or failed only as expected in RED, or marked `not-applicable` when local `cargo` execution is disallowed).
- **rust_coverage_measured**: `cargo llvm-cov` measured against 100%/90%/80% targets and gaps reported.

## Sources

- Source: ecc (`affaan-m/ecc`, release `v2.2.3`, commit `c05b2d6614f62f6db0047669aa4eefb223d478f9`): `skills/rust-testing/SKILL.md`, `commands/rust-test.md`, `rules/rust/testing.md`, and `rules/common/testing.md`.
- Intents mapped: `rust.test-write`, `rust.test-coverage`.
- Coexistence (ADR-0017): dropped upstream `/rust-test` slash command wrapper and `tdd-guide`/`/rust-build`/`/rust-review`/`verification-loop` delegations so MCoder's coordinator handles routing.
- Relations: complementary with `rust-development`, `rust-build-fix`, and `rust-review` (all bidirectional via `reads`).
