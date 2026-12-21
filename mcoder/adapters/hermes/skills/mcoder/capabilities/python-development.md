---
id: python-development
role: python-engineering
when: —
after: []
reads: ["python_review_report", "python_test_suite", "library_documentation", "postgres_changes_or_findings", "redis_changes_or_findings", "rabbitmq_changes_or_findings", "code_review_findings", "silent_failure_report"]
outputs: ["python_implementation"]
checks: ["idiomatic_typed_code", "boundary_security_clean", "tooling_config_valid", "static_checks_run"]
intent_checks: {"python.implement": ["idiomatic_typed_code", "boundary_security_clean", "static_checks_run"], "python.refactor": ["idiomatic_typed_code", "boundary_security_clean", "static_checks_run"], "python.tooling-setup": ["tooling_config_valid", "static_checks_run"]}
check_conditions: {"boundary_security_clean": "The changed Python code handles external inputs, secrets, files, shell commands, serialization, or database queries.", "static_checks_run": "The workspace contains Python source files and an environment where linters, formatters, or type checkers can run."}
intents: [{"id": "python.implement", "description": "Design and implement new Python modules, functions, classes, CLIs, services, or packages using idiomatic patterns, modern type annotations, immutable data models, EAFP error handling, context managers, concurrency, and boundary security hygiene.", "excludes": ["Writing or expanding pytest test suites alone without implementing production Python code.", "Read-only code review or merge approval without modifying source code.", "Non-Python programming languages."]}, {"id": "python.refactor", "description": "Refactor, simplify, type, or optimize existing Python code to meet PEP 8, immutability, size/nesting limits, memory/performance patterns, and anti-pattern cleanup, including fixing findings from a prior review. Starts also from the symptom: existing Python that is slow, memory-hungry or too tangled to change safely.", "excludes": ["Writing or expanding pytest tests alone without refactoring production code.", "Read-only code review without applying edits.", "Non-Python programming languages."]}, {"id": "python.tooling-setup", "description": "Set up or update Python package layout (src/ layout, __init__.py exports) and pyproject.toml configuration for formatting, linting, typing, security scanning, and pytest.", "excludes": ["Implementing application business logic.", "Writing application test cases.", "Auditing existing code for security or style defects."]}]
tools: [{"name": "filesystem-edit", "purpose": "Read and write Python modules, package layout files, and pyproject.toml in the target workspace.", "required": true}, {"name": "shell-exec", "purpose": "Run Python formatters, linters, type checkers, and security scanners (ruff, mypy, black, isort, bandit, pyright) and install missing dev tools when needed.", "required": false}]
hooks: []
conflicts: []
---
<!-- Modified by Mukade; see LICENSES and NOTICE.md. -->

# Python Development

Designs, implements, refactors, and configures idiomatic, typed, maintainable Python code.

## Behavior

For a requested fix, reuse relevant code_review_findings and silent_failure_report from this revision. Confirm the failure in the current code, preserve the agreed scope and link the regression test to that finding. A report alone gives no authority to edit.

When relevant outputs are present, use the verified library API or database, broker or client contract from recorded_outputs to guide this implementation.

1. **Read context first:** inspect target files, `pyproject.toml`/`setup.py` (`requires-python`), and any earlier `python_review_report` or `python_test_suite` in `recorded_outputs`. Open only the sections needed:
   - When `python.implement` → `<package_root>/scripts/ecc/skills/python-patterns/SKILL.source.md` (patterns, typing, error handling, concurrency) plus `rules/python/{coding-style,patterns,security}.md` and `rules/common/{coding-style,patterns,security}.md`.
   - When `python.refactor` → `<package_root>/scripts/ecc/skills/python-patterns/SKILL.source.md` (PEP 8, immutability, size/nesting limits, memory/performance, anti-patterns) and `rules/python/coding-style.md`.
   - When `python.tooling-setup` → `<package_root>/scripts/ecc/skills/python-patterns/SKILL.source.md` (package layout and `pyproject.toml`).
   - Across code edits, also apply Ponytail's smallest-complete-change and caller-tracing discipline (`<package_root>/scripts/ponytail/SKILL.source.md`), marking deliberate limits with `shortcut: <limit>, <when to upgrade>`.
2. **Apply core principles & typing:** prioritize readability, explicitness, EAFP (`try`/`except`), KISS, DRY, and YAGNI. Prefer immutable data (`@dataclass(frozen=True)`, `NamedTuple`, returning new copies rather than mutating inputs). Annotate all public signatures (Python 3.9+ built-in generics `list[T]`/`dict[K, V]`, `T | None` on 3.10+, `typing` fallback for 3.8-, `Protocol` for duck typing, `TypeVar` for generics; avoid unnecessary `Any`).
3. **Structure & error handling:** keep modules focused (200–400 lines typical, 800-line soft maintainability ceiling for source files), functions `< 50` lines, nesting `<= 4` levels (early returns), named constants over magic numbers, organized by feature/domain. Catch specific exceptions, chain with `raise ... from e`, define a domain exception hierarchy, and manage resources with `with` context managers. Use comprehensions for simple transforms, generators/`__slots__`/`"".join()` for memory/performance, `ThreadPoolExecutor` (I/O), `ProcessPoolExecutor` (CPU), or `asyncio` (async I/O). Apply Repository and consistent API envelope patterns where fitting (`rules/common/patterns.md`).
4. **Eliminate anti-patterns & enforce boundary security:** never use mutable defaults (`def f(x=None)`), bare `except`, `type() ==`, `== None`, `from mod import *`, or stray `print()` (use `logging`). Validate external inputs at boundaries; use parameterized SQL, list-arg `subprocess`, path normalization rejecting `..`, no `eval`/`exec`/unsafe `pickle`/YAML; load secrets from env (`os.environ["KEY"]` / `dotenv`), never hardcoded, and do not leak sensitive data in errors.
5. **Tooling & verification:** for `python.tooling-setup`, structure `src/<pkg>/`, `tests/`, `__init__.py` (`__all__`), and `pyproject.toml` (`black` line-length 88, `isort`, `ruff`, `mypy`, `pytest` options). Run available checks (`ruff check .`, `mypy .`, `black --check .`, `bandit -r src/`). If a needed dev CLI tool is missing, check presence (`<tool> --version`), announce in one line what is installed from PyPI and where (project/user scope first), install via the project's package manager or `pip install`, verify it answers, and never substitute another engine.

## Output handoff

Return `python_implementation` as JSON `{"files_changed": ["..."], "decisions": ["..."], "static_checks": {"ruff": "pass|fail|not-run", "mypy": "pass|fail|not-run", "bandit": "pass|fail|not-run"}, "skipped_or_risk": "..."}`. For a mapped step, submit outputs and checks via the coordinator's `step` or `record` command with the step's `map_id` and `capability`; for a direct step, run the `record --direct` line returned with the step. Read earlier outputs from `recorded_outputs` (or `<state_dir>/map.md`); never edit `<state_dir>/map.md` or `<state_dir>/state.json` directly.

## Checks

- **idiomatic_typed_code**: public signatures use accurate type hints, PEP 8/immutability/size limits (<50 lines, <=4 nesting) and context managers are respected, and Python anti-patterns (mutable defaults, bare `except`, `== None`, `type()==`, `import *`, stray `print()`) are absent.
- **boundary_security_clean**: external inputs are validated, secrets come only from environment/secret management, and injection/traversal/unsafe deserialization risks are avoided.
- **tooling_config_valid**: package layout and `pyproject.toml` specify `requires-python` and coherent `black`/`isort`/`ruff`/`mypy`/`pytest` settings.
- **static_checks_run**: applicable checks (`ruff`, `mypy`, `black --check`, `bandit`) were executed on changed Python files and their actual outcomes reported.

## Sources

- Source: ecc (`affaan-m/ecc`, release `v2.2.3`, commit `c05b2d6614f62f6db0047669aa4eefb223d478f9`): `skills/python-patterns/SKILL.md` (all sections), `rules/python/coding-style.md`, `rules/python/patterns.md`, `rules/python/security.md`, `rules/common/coding-style.md`, `rules/common/patterns.md`, `rules/common/security.md`, and the formatting/type-checking/`print()`-warning substance of `rules/python/hooks.md` (intake-only; `~/.claude/settings.json` hook wiring dropped); enriched by ponytail (`DietrichGebert/ponytail@4b36f09c`, release `v5.4.0`, MIT) `skills/ponytail/SKILL.md` packaged as `<package_root>/scripts/ponytail/SKILL.source.md`.
- Intents mapped: `python.implement`, `python.refactor`, `python.tooling-setup`.
- Coexistence (ADR-0017): dropped host-specific `~/.claude/settings.json` PostToolUse hook instructions from `rules/python/hooks.md` and `security-reviewer` agent delegation from `rules/common/security.md` so MCoder's coordinator owns routing and host portability; upstream `hooks/hooks.json` is outside `selected_paths` (uninspected, no hooks adopted).
- Relations: complementary with `python-testing` (bidirectional via `reads`: TDD runs `python-testing` before `python-development`, feature delivery runs `python-development` before `python-testing`); complementary with `python-review` (bidirectional via `reads`: `python-development` before `python-review` for pre-merge audit, or `python-review` before `python-development` to remediate findings); feeds `engineering-review` via optional `reads` on cross-stack audits and `engineering-debt` via `shortcut:` markers.
- Relations: use recorded RabbitMQ delivery and failure constraints from rabbitmq-engineering for affected client code. Verify them against this task without requiring broker work for unrelated code.
