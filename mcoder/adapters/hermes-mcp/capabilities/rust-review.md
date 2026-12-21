---
id: rust-review
role: rust-review
when: —
after: []
reads: ["rust_implementation", "rust_test_suite", "rust_build_report"]
outputs: ["rust_review_report"]
checks: ["rust_diff_and_checks", "rust_findings_formatted", "rust_verdict_stated"]
check_conditions: {"rust_diff_and_checks": "The workspace is a local Git/Cargo project where diff and/or cargo checks can run."}
intents: [{"id": "rust.review", "description": "Perform a read-only Rust code review of modified .rs files covering memory/FFI safety, error handling, ownership/lifetimes, async/concurrency, code quality, performance, and idiomatic best practices, ending with an Approve/Warning/Block verdict.", "excludes": ["Implementing or refactoring Rust code directly without producing a review report.", "Fixing failing cargo build errors.", "Writing new Rust test suites.", "Cross-stack diff reviews or whole-repository Ponytail audits (use engineering-review).", "Reviewing non-Rust code."]}]
tools: [{"name": "filesystem-read", "purpose": "Inspect modified .rs files and Cargo.toml without modifying code.", "required": true}, {"name": "shell-exec", "purpose": "Run git diff, cargo check, cargo clippy -- -D warnings, cargo fmt --check, cargo test, cargo audit, and cargo deny check when permitted.", "required": false}]
hooks: []
conflicts: []
---
<!-- Modified by Mukade; see LICENSES and NOTICE.md. -->

# Rust Review

Audits Rust changes in read-only mode for safety, error handling, ownership, concurrency, performance, and idioms with an approval verdict.

## Behavior

1. **Run gate checks & scope diff:** open needed sections in `<package_root>/scripts/ecc/agents/rust-reviewer.md`, `<package_root>/scripts/ecc/commands/rust-review.md`, `<package_root>/scripts/ecc/rules/rust/` (`coding-style.md`, `patterns.md`, `security.md`), `<package_root>/scripts/ecc/rules/common/` (`coding-style.md`, `security.md`), and (for fix examples) `<package_root>/scripts/ecc/skills/rust-patterns/SKILL.source.md`. Where local `cargo` execution is permitted, run `cargo check`, `cargo clippy -- -D warnings`, `cargo fmt --check`, and `cargo test` first (stopping and reporting if any fail), plus `cargo audit` / `cargo deny check` if installed; if workspace policy forbids local `cargo` runs, note that CI must stay green and review the diff directly. Inspect modified `.rs` files via `git diff HEAD~1 -- '*.rs'` (or `git diff <base>...HEAD -- '*.rs'` for PRs). Do not edit source files during review.
2. **Audit CRITICAL — Safety & Error Handling:**
   - Unchecked `unwrap()`/`expect()` in production paths, `unsafe` without `// SAFETY:` invariants, SQL string interpolation, unvalidated `std::process::Command` input, path traversal without canonicalization + prefix check, hardcoded secrets, unbounded untrusted deserialization, raw-pointer use-after-free.
   - Silenced `#[must_use]` results (`let _ = result;`), missing `.context()`/`.map_err()`, `panic!()`/`todo!()`/`unreachable!()` for recoverable errors, `Box<dyn Error>` in libraries instead of `thiserror`.
3. **Audit HIGH — Ownership, Concurrency & Quality:**
   - Gratuitous `.clone()`, `String` instead of `&str`/`impl AsRef<str>`, `Vec<T>` instead of `&[T]`, missing `Cow<'_, str>`, redundant explicit lifetimes.
   - Blocking calls in async (`std::thread::sleep`, `std::fs`), unjustified unbounded channels (`mpsc::channel()`/`unbounded_channel()` instead of bounded), ignored `Mutex` `PoisonError`, missing `Send`/`Sync` bounds, nested-lock deadlock risk.
   - Functions `> 50` lines, nesting `> 4` levels, wildcard `_ =>` on business-critical enums, dead code.
4. **Audit MEDIUM — Performance & Best Practices:**
   - Hot-path `to_string()`/`to_owned()`, allocations inside loops, missing `Vec::with_capacity(n)`, `.cloned()` where borrowing suffices, N+1 DB queries.
   - Unjustified `#[allow(...)]` clippy suppressions, missing `#[must_use]`, derive ordering (`Debug, Clone, PartialEq, Eq, Hash, Serialize, Deserialize`), missing `///` docs on `pub` items, `format!` for simple concatenation.
5. **Emit findings & verdict:** format every finding as `[SEVERITY] Issue title`, `File: path:line`, `Issue`, `Fix`. Conclude with severity counts and verdict: **Approve** (no CRITICAL/HIGH), **Warning** (MEDIUM only), or **Block** (CRITICAL or HIGH found).

## Output handoff

Return `rust_review_report` as JSON `{"files_reviewed": ["..."], "diagnostics": {"check": "...", "clippy": "...", "fmt": "...", "test": "..."}, "findings": [{"severity": "CRITICAL|HIGH|MEDIUM", "file": "path:line", "title": "...", "issue": "...", "fix": "..."}], "counts": {"critical": 0, "high": 0, "medium": 0}, "verdict": "Approve|Warning|Block"}`. Submit mapped steps via the coordinator's `step`/`record` command with `map_id` and `capability`, or run the returned `record --direct` line; never edit `<state_dir>/map.md` or `<state_dir>/state.json` directly.

## Checks

- **rust_diff_and_checks**: changed `.rs` files were inspected and cargo gate/audit diagnostics executed and reported (or CI deferral noted when local `cargo` runs are restricted).
- **rust_findings_formatted**: findings cover safety, error handling, ownership, concurrency, quality, performance, and best practices in `[SEVERITY]`, `File: path:line`, `Issue`, `Fix` format without modifying code.
- **rust_verdict_stated**: report concludes with CRITICAL/HIGH/MEDIUM counts and an explicit Approve/Warning/Block verdict.

## Sources

- Source: ecc (`affaan-m/ecc`, release `v2.2.3`, commit `c05b2d6614f62f6db0047669aa4eefb223d478f9`): `agents/rust-reviewer.md`, `commands/rust-review.md`, plus `rules/rust/{coding-style,patterns,security}.md`, `rules/common/{coding-style,security}.md`, `skills/rust-patterns/SKILL.md` (reference), and the `cargo fmt`/`clippy`/`check` checks from `rules/rust/hooks.md` (intake-only).
- Intents mapped: `rust.review`.
- Coexistence (ADR-0017): dropped upstream `/rust-review` slash command wrapper, subagent frontmatter (`model: sonnet`, `MUST BE USED for Rust projects`), Prompt Defense Baseline boilerplate, and `/rust-test`/`/rust-build`/`/code-review` delegations so MCoder's coordinator handles routing.
- Relations: complementary with `rust-development`, `rust-testing`, and `rust-build-fix` (all bidirectional via `reads`); beside `engineering-review` (this owns Rust safety/ownership/clippy reviews; `engineering-review` owns cross-stack lean/load reviews and whole-repo audits).
