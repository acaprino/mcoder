---
id: "silent-failure-review"
role: "error-handling-reviewer"
when: "—"
after: []
reads: ["code_review_findings","python_review_report","ts_react_review_report","rust_review_report"]
outputs: ["silent_failure_report"]
checks: ["handlers_traced","findings_grounded","review_only"]
intents: [{"id":"engineering.silent-failure-review","description":"Review code changes for suppressed errors, overly broad catches, unjustified fallbacks, misleading retries, logging gaps and inadequate feedback. Return a read-only report. Starts also from the symptom: failures that leave no error and no log, or code that carries on with a default after something failed.","excludes":["General review alone without an error-handling focus.","Implementing fixes.","Auditing Markdown documentation."]}]
tools: [{"name":"file-access","purpose":"Read the diff, code, error contracts, callers and the repository's error-handling instructions.","required":true},{"name":"shell","purpose":"Inspect the requested Git diff and find callers and handlers.","required":false}]
hooks: []
conflicts: []
---
<!-- Modified by Mukade; see LICENSES and NOTICE.md. -->

# Silent Failure Review

## Behavior

1. Open the packaged Silent Failure Hunter original. Use its Core Principles and Review Process on the requested diff or code scope. Earlier general or language review output can supply leads. Verify the affected handlers, callers and observable consequences directly.
2. Trace the listed catch, fallback, propagation, retry and feedback patterns. Look for an error that can reach each flagged branch and identify what fails to reach the user, operator or caller. Apply the project's documented logging, tracing and error-ID conventions.
3. Return findings in the original severity and output format with location, hidden errors, impact, fix and corrected example.

## Output handoff

Record silent_failure_report as JSON {"scope":"","findings":[{"location":"","severity":"","issue":"","hidden_errors":[],"impact":"","recommendation":"","example":""}],"limits":[]}.

## Checks

- handlers_traced — Identify the reviewed error paths, surrounding callers and the project's error-handling contracts.
- findings_grounded — Verify each finding has a concrete path, caller or operator impact and an actionable correction.
- review_only — Confirm this review produced findings and left target code untouched.

## Sources

- Source: claude-review (anthropics/claude-plugins-official@c80641376a68572b51532626e94bc895725495a3, Apache-2.0). Open <package_root>/scripts/claude-review/plugins/pr-review-toolkit/agents/silent-failure-hunter.md.
- Upstream comparison, 2026-12-04 (e599fbce to c8064137). The agent file, the plugin's README and its license are byte-identical: the upstream commits change another plugin of the repository (security-guidance), whose new test file was read and excluded.
- Changes for coexistence (ADR-0017): semantic routing replaces the Claude agent's invocation examples and automatic triggers. Logging names, Sentry/Statsig and constants/errorIds.ts describe the original project's conventions. Check the target repository for its equivalents before reporting a violation. Preserve the underlying logging, feedback, catch specificity, fallback and propagation standards.
