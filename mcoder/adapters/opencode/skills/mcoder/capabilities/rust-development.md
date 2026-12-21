---
id: rust-development
role: rust-engineering
when: —
after: []
reads: ["rust_review_report", "rust_test_suite", "rust_build_report", "library_documentation", "postgres_changes_or_findings", "redis_changes_or_findings", "rabbitmq_changes_or_findings", "code_review_findings", "silent_failure_report"]
outputs: ["rust_implementation"]
checks: ["ownership_and_errors_sound", "rust_safety_and_security_clean", "cargo_checks_run"]
intent_checks: {"rust.implement": ["ownership_and_errors_sound", "rust_safety_and_security_clean", "cargo_checks_run"], "rust.refactor": ["ownership_and_errors_sound", "rust_safety_and_security_clean", "cargo_checks_run"]}
check_conditions: {"rust_safety_and_security_clean": "The changed Rust code uses unsafe/FFI, handles external inputs, secrets, SQL queries, filesystem paths, or OS commands.", "cargo_checks_run": "The target workspace permits running local cargo commands."}
intents: [{"id": "rust.implement", "description": "Design and implement new Rust crates, modules, types, traits, and sync/async logic using idiomatic ownership/borrowing, Result/? error propagation (thiserror/anyhow), enum state machines, newtypes, builders, sealed traits, safe concurrency, and boundary/FFI safety.", "excludes": ["Writing or expanding Rust test suites or Criterion benchmarks alone without implementing production code.", "Diagnosing and fixing failing cargo compilation or borrow-checker errors.", "Read-only Rust code review without modifying source files.", "Non-Rust languages."]}, {"id": "rust.refactor", "description": "Refactor or optimize existing Rust code to eliminate gratuitous cloning, production unwrap()/panic!(), blocking calls in async, wildcard matches on business enums, loop allocations, oversized functions (>50 lines), deep nesting (>4 levels), and clippy warnings.", "excludes": ["Writing Rust test suites alone without refactoring production code.", "Fixing broken cargo compilation failures.", "Read-only Rust review without applying edits.", "Non-Rust languages."]}]
tools: [{"name": "filesystem-edit", "purpose": "Read and write Rust source files (.rs) and Cargo.toml in the target workspace.", "required": true}, {"name": "shell-exec", "purpose": "Run cargo fmt, cargo check, cargo clippy -- -D warnings, cargo audit, or cargo deny check when permitted by the workspace.", "required": false}]
hooks: []
conflicts: []
---
<!-- Modified by Mukade; see LICENSES and NOTICE.md. -->

# Rust Development

Designs, implements, and refactors safe, idiomatic, performant Rust code with strict ownership, error handling, and minimal unsafe surface.

## Behavior

For a requested fix, reuse relevant code_review_findings and silent_failure_report from this revision. Confirm the failure in the current code, preserve the agreed scope and link the regression test to that finding. A report alone gives no authority to edit.

When relevant outputs are present, use the verified library API or database, broker or client contract from recorded_outputs to guide this implementation.

1. **Read context & originals:** inspect `Cargo.toml` (edition, `rust-version`, dependencies), target modules, and any `rust_review_report`, `rust_test_suite`, or `rust_build_report` in `recorded_outputs`. Open only the needed sections:
   - When `rust.implement` → `<package_root>/scripts/ecc/skills/rust-patterns/SKILL.source.md` (ownership, `Result`/`?`, enums/traits, concurrency, crate layout) plus `rules/rust/{coding-style,patterns,security}.md` and `rules/common/{coding-style,patterns,security}.md`.
   - When `rust.refactor` → `<package_root>/scripts/ecc/skills/rust-patterns/SKILL.source.md` (cloning, unwrap/panic cleanup, blocking-in-async, allocations, clippy) and `rules/rust/coding-style.md`.
   - Across code edits, also apply Ponytail's smallest-complete-change and caller-tracing discipline (`<package_root>/scripts/ponytail/SKILL.source.md`), marking deliberate limits with `shortcut: <limit>, <when to upgrade>`.
2. **Ownership, types & error handling:** borrow (`&T`, `&str`, `&[T]`) by default, use `Cow<'_, T>` to avoid conditional allocations, and accept `impl Into<String>` in owning constructors — never clone blindly to satisfy the borrow checker. Propagate errors with `Result<T, E>` and `?` (never `unwrap()`/`expect()`/`panic!()`/`todo!()` in production paths); use `thiserror` for structured library errors (not `Box<dyn Error>`) and `anyhow` + `.with_context(...)` for applications. Model valid states with enums and exhaustive `match` (no `_ =>` catch-all for business-critical enums); use newtypes, builders, sealed traits, Repository traits (`Send + Sync`), Service structs, and `ApiResponse<T>` enum envelopes where fitting.
3. **Iterators, concurrency & crate structure:** prefer iterator chains and `collect::<Result<Vec<_>, _>>()` over imperative accumulation; pre-allocate with `Vec::with_capacity(n)` when size is known. Use `Arc<Mutex<T>>` (handling `PoisonError` or consistent lock order), bounded channels (`sync_channel(n)` / `tokio::sync::mpsc::channel(n)`), and Tokio async (`tokio::time::timeout`, `tokio::time::sleep`) — never block the async executor with `std::thread::sleep` or sync `std::fs`. Organize by domain (`src/<domain>/`), keep visibility minimal (`pub(crate)` by default, re-export public API from `lib.rs`), follow Rust naming (`snake_case`/`PascalCase`/`SCREAMING_SNAKE_CASE`), functions `< 50` lines, nesting `<= 4`, rustfmt 4-space / 100-char width, and `///` docs on `pub` items.
4. **Unsafe & security hygiene:** minimize `unsafe` (never to bypass the borrow checker or transmute unrelated types); every `unsafe` block and `unsafe fn` requires a complete `// SAFETY:` / `# Safety` invariant comment. Parse, don't validate at system boundaries (newtypes); use parameterized SQL (`sqlx`/`diesel`/`sea-orm`), validated `std::process::Command` args, canonicalized path prefix checks, `std::env::var` failing fast for secrets, and structured `tracing`/`log` without leaking internal paths or DB errors to clients.
5. **Checks:** run `cargo fmt`, `cargo check`, and `cargo clippy -- -D warnings` (plus `cargo audit`/`cargo deny check` when installed). If the workspace policy forbids local `cargo` builds (compiling only in CI), run `cargo fmt` if allowed and report that compilation/clippy wait for CI.

## Output handoff

Return `rust_implementation` as JSON `{"files_changed": ["..."], "decisions": ["..."], "cargo_checks": {"fmt": "pass|fail|not-run", "check": "pass|fail|deferred-to-ci", "clippy": "pass|fail|deferred-to-ci"}, "skipped_or_risk": "..."}`. Submit mapped steps via the coordinator's `step`/`record` command with `map_id` and `capability`, or run the returned `record --direct` line; never edit `<state_dir>/map.md` or `<state_dir>/state.json` directly.

## Checks

- **ownership_and_errors_sound**: idiomatic borrowing (`&str`/`&[T]`/`Cow`, no gratuitous `.clone()`), `Result`/`?` with `thiserror`/`anyhow` and zero production `unwrap()`, exhaustive enum matching, minimal `pub` surface, and rustfmt/clippy discipline.
- **rust_safety_and_security_clean**: every `unsafe` block has a verified `// SAFETY:` comment; inputs parsed at boundaries, parameterized queries, env-based secrets, and non-leaking error responses.
- **cargo_checks_run**: `cargo fmt`, `cargo check`, and `cargo clippy -- -D warnings` run and reported (or marked `not-applicable` with reason when local `cargo` compilation is disallowed).

## Sources

- Source: ecc (`affaan-m/ecc`, release `v2.2.3`, commit `c05b2d6614f62f6db0047669aa4eefb223d478f9`): `skills/rust-patterns/SKILL.md`, `rules/rust/{coding-style,patterns,security}.md`, `rules/common/{coding-style,patterns,security}.md`, and the `cargo fmt`/`clippy`/`check` guidance of `rules/rust/hooks.md` (intake-only); enriched by ponytail (`DietrichGebert/ponytail@4b36f09c`, release `v5.4.0`, MIT) `skills/ponytail/SKILL.md` packaged as `<package_root>/scripts/ponytail/SKILL.source.md`.
- Intents mapped: `rust.implement`, `rust.refactor`.
- Coexistence (ADR-0017): dropped Claude-only `~/.claude/settings.json` hook wiring from `rules/rust/hooks.md` and `security-reviewer` delegation from `rules/common/security.md`; upstream `hooks/hooks.json` is outside `selected_paths` (uninspected).
- Relations: complementary with `rust-testing`, `rust-build-fix`, and `rust-review` (all bidirectional via `reads`); feeds `engineering-review` via optional `reads` on cross-stack audits and `engineering-debt` via `shortcut:` markers; beside `python-*` and `typescript-react-*` (distinct language tracks).
- Relations: use recorded RabbitMQ delivery and failure constraints from rabbitmq-engineering for affected client code. Verify them against this task without requiring broker work for unrelated code.
