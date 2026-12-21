---
id: python-testing
role: python-testing
when: —
after: []
reads: ["python_implementation", "python_review_report"]
outputs: ["python_test_suite"]
checks: ["tests_isolated_and_clear", "pytest_passes", "coverage_measured"]
intent_checks: {"python.test-write": ["tests_isolated_and_clear", "pytest_passes", "coverage_measured"], "python.test-coverage": ["pytest_passes", "coverage_measured"]}
check_conditions: {"coverage_measured": "pytest-cov is available or installable and the task requests or affects package test coverage."}
intents: [{"id": "python.test-write", "description": "Design and write Python unit, integration, or E2E tests with pytest following TDD (RED-GREEN-REFACTOR) and AAA structure, using fixtures, conftest.py, parametrization, custom markers, mocking with autospec, pytest-asyncio, pytest.raises, and tmp_path.", "excludes": ["Implementing production Python modules without writing or updating tests.", "Running a static-analysis or security code review of production code.", "Non-Python test frameworks."]}, {"id": "python.test-coverage", "description": "Configure pytest (pytest.ini or pyproject.toml, strict markers) and audit or expand Python test coverage toward 80%+ overall and 100% on critical paths using pytest --cov.", "excludes": ["Implementing unrelated production features.", "Static linting or security code review.", "Non-Python test suites."]}]
tools: [{"name": "filesystem-edit", "purpose": "Create or edit pytest test modules, conftest.py, and pytest configuration files.", "required": true}, {"name": "shell-exec", "purpose": "Run pytest and pytest --cov and install missing pytest packages when required by the task.", "required": true}]
hooks: []
conflicts: []
---
<!-- Modified by Mukade; see LICENSES and NOTICE.md. -->

# Python Testing

Builds and verifies Python test suites with `pytest`, TDD discipline, fixtures, mocking, and coverage checks.

## Behavior

1. **Read context & originals:** inspect the code under test, existing `tests/` layout, `pytest.ini`/`pyproject.toml`, and any `python_implementation` or `python_review_report` in `recorded_outputs`. Open the relevant sections of `<package_root>/scripts/ecc/skills/python-testing/SKILL.source.md` plus `<package_root>/scripts/ecc/rules/python/testing.md` and `<package_root>/scripts/ecc/rules/common/testing.md`.
2. **Follow TDD & AAA structure:** when developing new behavior or fixing bugs, follow RED (write failing test and confirm it fails) -> GREEN (minimal implementation) -> REFACTOR (improve keeping tests green). Structure tests with Arrange-Act-Assert and descriptive behavior names (e.g., `test_user_login_with_invalid_credentials_fails`). Cover Unit, Integration, and E2E tiers organized under `tests/unit/`, `tests/integration/`, `tests/e2e/` with shared fixtures in `tests/conftest.py`.
3. **Apply pytest idioms:** use `@pytest.fixture` (appropriate `function`/`module`/`session` scopes, `yield` teardown, `params`, `autouse=True` only when needed), `@pytest.mark.parametrize` with readable `ids`, custom markers (`unit`, `integration`, `slow`) registered under `--strict-markers`, `pytest.raises(Exc, match=...)` for exceptions, `tmp_path` for temp files, `unittest.mock.patch` with `autospec=True` (`PropertyMock`, `mock_open` where appropriate), and `@pytest.mark.asyncio` with `assert_awaited_once` for async code. Test behavior, not internals; isolate every test; never share mutable state, catch exceptions manually in tests, use `print()`, or over-mock.
4. **Measure coverage & configure pytest:** target **80%+ overall coverage** and **100% on critical paths** using `pytest --cov=<pkg> --cov-report=term-missing` (and `--cov-report=html` when requested). For `python.test-coverage`, configure `pytest.ini` or `[tool.pytest.ini_options]` in `pyproject.toml` with `testpaths`, discovery globs, `--strict-markers`, and marker declarations.
5. **Run & handle missing tools:** run `pytest` (or targeted flags `-v`, `-m "not slow"`, `-x`, `--lf`, `-k`). If `pytest`, `pytest-cov`, or `pytest-asyncio` is missing, check (`pytest --version`), state in one line what is installed from PyPI and where (project/user env first), install via the project's package manager or `pip install`, verify it answers, and never substitute another test runner. Fix implementation bugs rather than weakening tests unless the test itself is wrong.

## Output handoff

Return `python_test_suite` as JSON `{"test_files": ["..."], "config_changed": ["..."], "pytest_result": {"passed": 0, "failed": 0, "skipped": 0}, "coverage_pct": null, "uncovered_critical": []}`. For a mapped step, submit outputs and checks via the coordinator's `step` or `record` command with the step's `map_id` and `capability`; for a direct step, run the `record --direct` line returned with the step. Read earlier outputs from `recorded_outputs` (or `<state_dir>/map.md`); never edit `<state_dir>/map.md` or `<state_dir>/state.json` directly.

## Checks

- **tests_isolated_and_clear**: tests verify behavior using AAA structure, descriptive names, fixtures/`tmp_path`/scoped mocks (`autospec=True`), `pytest.raises`, and no shared state or `print()`.
- **pytest_passes**: `pytest` was executed on the target suite and passes (or fails solely on the expected new behavior in an explicit TDD RED step).
- **coverage_measured**: `pytest --cov` measured coverage against the 80%+ overall and 100% critical-path targets and reported any gaps.

## Sources

- Source: ecc (`affaan-m/ecc`, release `v2.2.3`, commit `c05b2d6614f62f6db0047669aa4eefb223d478f9`): `skills/python-testing/SKILL.md` (all sections), `rules/python/testing.md`, and `rules/common/testing.md`.
- Intents mapped: `python.test-write`, `python.test-coverage`.
- Coexistence (ADR-0017): dropped `tdd-guide` upstream agent delegation in `rules/common/testing.md` so MCoder's coordinator handles routing directly; no hooks adopted (upstream `hooks/hooks.json` outside `selected_paths`, uninspected).
- Relations: complementary with `python-development` (bidirectional via `reads`: precedes it in TDD RED-GREEN-REFACTOR or follows it to cover new/refactored code); complementary with `python-review` (bidirectional via `reads`: precedes review to supply coverage evidence or follows review to add regression tests for findings).
