---
id: "test-gap-analysis"
role: "test-gap-analyst"
when: "—"
after: []
reads: ["python_test_suite","ts_react_test_suite","rust_test_suite"]
outputs: ["test_gap_report"]
checks: ["scope_mapped","witnesses_distinguish_public_outcomes","execution_evidence_recorded","mutations_restored","added_tests_verify_gaps"]
intent_checks: {"test-gap.assess":["scope_mapped","witnesses_distinguish_public_outcomes"],"test-gap.per-test":["scope_mapped","witnesses_distinguish_public_outcomes"],"test-gap.verify":["scope_mapped","witnesses_distinguish_public_outcomes","execution_evidence_recorded","mutations_restored"],"test-gap.close":["scope_mapped","witnesses_distinguish_public_outcomes","execution_evidence_recorded","mutations_restored","added_tests_verify_gaps"]}
check_conditions: {"mutations_restored":"At least one temporary mutation was applied.","added_tests_verify_gaps":"At least one verified survivor or demonstrated No coverage outcome called for a test addition."}
intents: [{"id":"test-gap.assess","description":"Assess whether an existing test suite detects caller-visible changes. Map outcomes to assertions and report credible gaps from source without executing mutations. Starts also from the symptom: bugs reach production although the suite is green.","excludes":["Creating a test suite from scratch.","Execution of candidate mutations or adding missing tests.","Line or branch coverage metrics alone."]},{"id":"test-gap.per-test","description":"Assess explicitly named individual tests in per-test-read-only mode using the provided test and production context. Return per-test evidence in the caller's format.","excludes":["A suite audit or grading workflow.","Running tests or editing files."]},{"id":"test-gap.verify","description":"Verify that candidates survive existing tests, or conduct an explicitly exhaustive audit. Run the existing baseline and isolate each authorized temporary mutation.","excludes":["Adding tests to close gaps.","Starting a new suite."]},{"id":"test-gap.close","description":"Add focused tests to close confirmed gaps in an existing suite after mapping public outcomes and distinguishing witnesses.","excludes":["Creating a new suite from scratch.","Unrelated production rewrites."]}]
tools: [{"name":"file-access","purpose":"Read production code and its tests, and edit tests or temporary mutation targets when the intent calls for it.","required":true},{"name":"shell","purpose":"Execute the canonical test baseline, a relevant mutation run or the final suite when requested.","required":false}]
hooks: []
conflicts: []
---
<!-- Modified by Mukade; see LICENSES and NOTICE.md. -->

# Test Gap Analysis

## Behavior

1. Read the packaged test-gap-analysis original. For test-gap.per-test, read only its Composition dispatch and the referenced per-test-read-only.md workflow before returning the per-test ledger. The other intents use Decision flow. When framework or assertion semantics are unclear, open the relevant file through the packaged test-analysis-extensions catalog. Earlier language test outputs may identify the suite and runner.
2. Map each in-scope public observation to existing assertions and give every reported gap a fixed witness with distinct original and hypothetical observations. Use the named scope and rank findings as the original prescribes. Follow its baseline rules for requested execution and distinguish No coverage, Candidate survivor (unverified), Likely killed, Killed and Survived.
3. For test-gap.verify, apply the original's execution and restoration rules. Use mutation-catalog.md for an exhaustive audit. For test-gap.close, add tests only for verified survivors or demonstrated No coverage. Where applicable prove the new test rejects the original mutation, restore the production source, run the focused clean suite and use any supplied canonical verifier. When execution is unavailable, state the gap in evidence and keep static conclusions distinct.
4. Return the original's user-facing format for the requested mode.

## Output handoff

Record test_gap_report as JSON {"scope":"","mode":"","verdict":null,"baseline":{"status":"","evidence":""},"findings":[{"outcome":"","witness":"","original":"","candidate":"","classification":"","evidence":"","smallest_test":""}],"added_tests":[]}. For per-test mode include the test's stable identifier and availability in each row. Omit a suite verdict for per-test mode.

## Checks

- scope_mapped — Record the requested test scope, caller-visible outcomes and the assertions that exercise them.
- witnesses_distinguish_public_outcomes — Show original and candidate observations under the same input for each candidate and distinguish an unexecuted inference.
- execution_evidence_recorded — Record the baseline and actual assertion results or why execution is unavailable.
- mutations_restored — Verify each temporarily applied mutation was reverted and protected files are unchanged when required.
- added_tests_verify_gaps — Match each added test to a documented gap and give the requested final verification evidence.

## Sources

- Source: dotnet-test (dotnet/skills@399a0f3a87aef59b5ded28454fc600dfbdb533c9, MIT). Open <package_root>/scripts/dotnet-test/plugins/dotnet-test/skills/test-gap-analysis/SKILL.source.md and the selected files in its references/ directory. The supporting catalog is <package_root>/scripts/dotnet-test/plugins/dotnet-test/skills/test-analysis-extensions/SKILL.source.md.
- Changes for coexistence (ADR-0017): the coordinator routes the original modes. The source's reference-only catalog remains reference-only. For a new suite, use the relevant MCoder language testing capability when one exists. The actual original controls mutation budgets, evidence and output formats.
