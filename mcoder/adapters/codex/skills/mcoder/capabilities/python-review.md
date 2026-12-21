---
id: python-review
role: python-review
when: —
after: []
reads: ["python_implementation", "python_test_suite"]
outputs: ["python_review_report"]
checks: ["diff_and_static_analysis", "severity_findings_formatted", "approval_verdict_stated"]
check_conditions: {"diff_and_static_analysis": "The target workspace is a local repository or Python project where git diff and/or Python static analysis tools can run."}
intents: [{"id": "python.review", "description": "Perform a read-only Python code review of modified files, a PR, or modules covering security, error handling, typing, idioms, quality, concurrency, version compatibility, framework pitfalls, and static analysis with a severity verdict.", "excludes": ["Implementing new Python features or directly modifying production code without producing a review report.", "Writing or expanding pytest test suites.", "Cross-stack diff reviews or whole-repository Ponytail audits (use engineering-review).", "Reviewing non-Python code."]}]
tools: [{"name": "filesystem-read", "purpose": "Inspect Python source files, pyproject.toml/setup.py, and test files without modifying production code.", "required": true}, {"name": "shell-exec", "purpose": "Run git diff and Python diagnostic tools (ruff, mypy, pylint, black --check, isort --check-only, bandit, pip-audit, safety, pytest --cov).", "required": false}]
hooks: []
conflicts: []
---
<!-- Modified by Mukade; see LICENSES and NOTICE.md. -->

# Python Review

Audits Python code for security, error handling, typing, idioms, quality, and framework pitfalls with a structured verdict.

## Behavior

1. **Scope & references:** identify target `.py` files via `git diff -- '*.py'` (or explicitly named paths/PR diff) and read any `python_implementation` or `python_test_suite` in `recorded_outputs`. Open the needed sections of `<package_root>/scripts/ecc/agents/python-reviewer.md`, `<package_root>/scripts/ecc/commands/python-review.md`, `<package_root>/scripts/ecc/rules/python/security.md`, `<package_root>/scripts/ecc/rules/common/security.md`, `<package_root>/scripts/ecc/rules/common/coding-style.md`, and (for idiomatic fix examples) `<package_root>/scripts/ecc/skills/python-patterns/SKILL.source.md`. Do not modify production files during this review step.
2. **Run automated diagnostics:** execute available checks without editing code: `ruff check .`, `mypy .`, `pylint`, `black --check .`, `isort --check-only .`, `bandit -r .`, `pip-audit`, `safety check`, and `pytest --cov=<pkg> --cov-report=term-missing`. Record exact pass/warning/fail output for each tool run and explicitly note any tool not installed (installing a missing CLI tool only when the review task requires running it, using narrowest scope and announcing in one line).
3. **Audit by severity:**
   - **CRITICAL:** security (SQL/command injection, path traversal, `eval`/`exec`, unsafe `pickle`/YAML load, hardcoded secrets, weak crypto MD5/SHA1, sensitive error leakage, web XSS/CSRF/auth/rate-limiting) and error handling (bare `except`, swallowed exceptions, missing `with` context managers).
   - **HIGH:** type hints (untyped public functions, avoidable `Any`, missing `Optional`/union), Pythonic idioms (mutable defaults, C-style loops vs comprehensions, `type()==` vs `isinstance()`, magic numbers vs `Enum`/constants, string `+=` in loops), code quality (functions `> 50` lines, `> 5` params needing a dataclass, `> 4` nesting levels, source files `> 800` lines, duplication), and concurrency (shared state without `threading.Lock`, sync/async misuse, N+1 queries).
   - **MEDIUM:** PEP 8 (imports, naming, spacing), missing public docstrings, `print()` instead of `logging`, `from mod import *`, `== None` vs `is None`, shadowing builtins, non-f-strings, unnecessary intermediate lists, and Python version compatibility against `pyproject.toml`/`setup.py` (3.5+ typing, 3.6+ f-strings, 3.8+ `:=`/pos-only, 3.10+ `match`/`X | None`).
4. **Check framework specifics when present:** Django (`select_related`/`prefetch_related`, `transaction.atomic()`, migrations, raw SQL vs ORM), FastAPI (CORS, Pydantic validation, response models, non-blocking async, dependency injection), Flask (app/request context, error handlers, CSRF, blueprints, config).
5. **Emit report & verdict:** format every finding as `[SEVERITY] Issue title`, `File: path:line`, `Issue: ...`, `Fix: ...`. Conclude with severity counts and approval verdict: **PASS: Approve** (no CRITICAL or HIGH), **WARNING** (MEDIUM only), or **FAIL: Block** (CRITICAL or HIGH found).

## Output handoff

Return `python_review_report` as JSON `{"files_reviewed": ["..."], "diagnostics": {"ruff": "...", "mypy": "...", "bandit": "..."}, "findings": [{"severity": "CRITICAL|HIGH|MEDIUM", "file": "path:line", "title": "...", "issue": "...", "fix": "..."}], "counts": {"critical": 0, "high": 0, "medium": 0}, "verdict": "PASS|WARNING|FAIL"}`. For a mapped step, submit outputs and checks via the coordinator's `step` or `record` command with the step's `map_id` and `capability`; for a direct step, run the `record --direct` line returned with the step. Read earlier outputs from `recorded_outputs` (or `<state_dir>/map.md`); never edit `<state_dir>/map.md` or `<state_dir>/state.json` directly.

## Checks

- **diff_and_static_analysis**: target `.py` files were inspected and available diagnostic checks (`ruff`, `mypy`, `black --check`, `isort --check-only`, `bandit`, `pip-audit`/`safety`, `pytest --cov`) were run and reported.
- **severity_findings_formatted**: every finding uses `[SEVERITY]`, `File: path:line`, `Issue`, and `Fix`, covering security, error handling, types, idioms, quality thresholds, version compatibility, and applicable frameworks.
- **approval_verdict_stated**: report concludes with CRITICAL/HIGH/MEDIUM counts and an explicit PASS/WARNING/FAIL verdict matching the approval criteria.

## Sources

- Source: ecc (`affaan-m/ecc`, release `v2.2.3`, commit `c05b2d6614f62f6db0047669aa4eefb223d478f9`): `agents/python-reviewer.md` (Review Priorities, Diagnostic Commands, Review Output Format, Approval Criteria, Framework Checks), `commands/python-review.md` (all review categories, automated checks, framework checks, common fixes, Python version compatibility), plus `rules/python/security.md`, `rules/common/security.md`, `rules/common/coding-style.md`, `skills/python-patterns/SKILL.md` (reference examples), and the `print()`/formatter/type-checker checks of `rules/python/hooks.md` (intake-only).
- Intents mapped: `python.review`.
- Coexistence (ADR-0017): dropped upstream `/python-review` slash command wrapper, subagent frontmatter (`model: sonnet`, `MUST BE USED for Python projects`), generic Prompt Defense Baseline boilerplate, and cross-command delegation (`tdd-guide`, `security-reviewer`, `/code-review`, `/build-fix`) so MCoder's coordinator manages routing; upstream `hooks/hooks.json` is outside `selected_paths` (uninspected, no hooks adopted).
- Relations: complementary with `python-development` (bidirectional via `reads`: audits newly written/refactored code or supplies findings for a subsequent refactor step); complementary with `python-testing` (bidirectional via `reads`: inspects test/coverage evidence or surfaces bugs for regression tests); beside `engineering-review` (this owns Python static/typing/framework reviews; `engineering-review` owns cross-stack lean/load reviews and whole-repo audits).
