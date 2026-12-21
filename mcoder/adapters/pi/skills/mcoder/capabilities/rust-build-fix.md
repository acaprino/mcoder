---
id: rust-build-fix
role: rust-build-fix
when: —
after: []
reads: ["rust_implementation", "rust_test_suite", "rust_review_report"]
outputs: ["rust_build_report"]
checks: ["surgical_rust_fixes", "cargo_build_reverified"]
check_conditions: {"cargo_build_reverified": "The workspace permits running local cargo commands."}
intents: [{"id": "rust.build-fix", "description": "Diagnose and surgically resolve Rust compilation errors, borrow-checker and lifetime errors, trait mismatches, async Send errors, Cargo.toml dependency/feature/workspace/edition/MSRV failures, and cargo clippy warnings. Starts also from the symptom: the crate no longer compiles or clippy fails the build.", "excludes": ["Implementing new Rust features or broad architectural refactoring.", "Read-only Rust code review without modifying code.", "Writing new Rust test suites.", "Non-Rust builds."]}]
tools: [{"name": "filesystem-edit", "purpose": "Apply minimal, surgical edits to .rs files and Cargo.toml to fix compilation and clippy errors.", "required": true}, {"name": "shell-exec", "purpose": "Run cargo check, cargo clippy -- -D warnings, cargo fmt --check, cargo tree, and cargo test when permitted.", "required": false}]
hooks: []
conflicts: []
---
<!-- Modified by Mukade; see LICENSES and NOTICE.md. -->

# Rust Build Resolver

Fixes Rust compilation, borrow-checker, lifetime, trait, Cargo dependency, and clippy errors with minimal surgical changes.

## Behavior

1. **Capture diagnostics & references:** read `<package_root>/scripts/ecc/agents/rust-build-resolver.md`, `<package_root>/scripts/ecc/commands/rust-build.md`, and (as reference) `<package_root>/scripts/ecc/skills/rust-patterns/SKILL.source.md`. Obtain exact compiler/clippy diagnostics — either by running `cargo check 2>&1`, `cargo clippy -- -D warnings 2>&1`, `cargo fmt --check 2>&1`, and `cargo tree --duplicates 2>&1` where local `cargo` runs are permitted, or from the CI failure log when local compilation is forbidden.
2. **Fix in priority order, one error at a time:** resolve build errors first, then clippy warnings, then formatting. Read the affected file to understand ownership and lifetime context before editing. Apply the simplest root-cause fix (`E0502` end immutable borrow before mutable access, owned return instead of dangling reference, `swap_remove`/ownership transfer, drop non-`Send` values before `.await`, `<Type as Trait>::method()`, missing trait `use`/derive, targeted `cargo update -p <crate>`, `--workspace`/`--features` checks, and `edition`/`rust-version` MSRV alignment).
3. **Hard guardrails:** keep changes strictly surgical (no unrelated refactoring); **never** use `unsafe` to bypass the borrow checker, **never** add `.unwrap()` to silence type errors (propagate with `?`), and **never** add `#[allow(unused)]` without explicit user approval.
4. **Verify after every fix & honor stop conditions:** re-run `cargo check` after each fix (then `cargo clippy -- -D warnings` and `cargo test` when green) where local execution is permitted. Stop and report immediately if the same error persists after **3 fix attempts**, a fix introduces more errors than it resolves, or the error requires architectural/data-ownership redesign beyond build resolution.
5. **Report format:** record each `[FIXED] <file>:<line>` with error code, fix, and remaining count, ending with `Build Status: SUCCESS/FAILED | Errors Fixed: N | Files Modified: <list>`.

## Output handoff

Return `rust_build_report` as JSON `{"status": "SUCCESS|FAILED|DEFERRED-TO-CI", "errors_fixed": [{"file": "...", "code": "E0502", "fix": "..."}], "files_modified": ["..."], "blockers": []}`. Submit mapped steps via the coordinator's `step`/`record` command with `map_id` and `capability`, or run the returned `record --direct` line; never edit `<state_dir>/map.md` or `<state_dir>/state.json` directly.

## Checks

- **surgical_rust_fixes**: fixes target root causes with minimal diffs, zero `unsafe` workarounds, zero added `.unwrap()`, zero unapproved `#[allow(unused)]`, and strict 3-attempt stop-condition compliance.
- **cargo_build_reverified**: `cargo check`, `cargo clippy -- -D warnings`, and `cargo test` verified after fixes (or marked `not-applicable` with CI verification note when local `cargo` execution is disallowed) and final status reported.

## Sources

- Source: ecc (`affaan-m/ecc`, release `v2.2.3`, commit `c05b2d6614f62f6db0047669aa4eefb223d478f9`): `agents/rust-build-resolver.md`, `commands/rust-build.md`, and `skills/rust-patterns/SKILL.md` (reference).
- Intents mapped: `rust.build-fix`.
- Coexistence (ADR-0017): dropped upstream `/rust-build` slash command wrapper, subagent frontmatter (`model: sonnet`), Prompt Defense Baseline boilerplate, and `/rust-test`/`/rust-review`/`verification-loop` delegations so MCoder's coordinator manages routing.
- Relations: complementary with `rust-development`, `rust-testing`, and `rust-review` (all bidirectional via `reads`).
