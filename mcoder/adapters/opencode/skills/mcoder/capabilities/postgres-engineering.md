---
id: "postgres-engineering"
role: "postgres-specialist"
when: "—"
after: []
reads: ["library_documentation"]
outputs: ["postgres_changes_or_findings"]
checks: ["postgres_scope_identified","rules_applied","sql_evidence_reported"]
intents: [{"id":"data.postgres","description":"Design, edit or review PostgreSQL SQL, schemas, migrations, indexes, policies and database features. Diagnose query plans, connection exhaustion, locks and tenant visibility. Starts also from the symptom: queries that got slow, connections running out, statements stuck waiting on locks, or a tenant seeing rows that are not theirs.","excludes":["Non-PostgreSQL databases.","Client code unrelated to PostgreSQL behavior."]}]
tools: [{"name":"file-access","purpose":"Read the schema, SQL, database version and migration tooling or edit the requested PostgreSQL artifacts.","required":true},{"name":"shell","purpose":"Run the applicable database or repository checks when available and authorized.","required":false}]
hooks: []
conflicts: []
---
<!-- Modified by Mukade; see LICENSES and NOTICE.md. -->

# PostgreSQL Engineering

## Behavior

1. Determine the PostgreSQL task, affected schema or query, server version, migration tooling and the application's data path. Reuse earlier version-specific documentation evidence when relevant.
2. Open the packaged Supabase skill before writing or reviewing SQL. Select applicable rules in its impact order and use the pinned examples and cautions. Read references/_sections.md when needed to navigate query, conn, security, schema, lock, data, monitor and advanced rule files. Keep evidence scoped to the requested artifacts.
3. Implement an authorized database change or produce the requested review. Use actual plans or test results when supplied or obtained. Identify the data distribution, indexes, constraints and access context needed by the rule. For app code that invokes the database, share the resulting SQL schema and assumptions with the language implementation capability.

## Output handoff

Record postgres_changes_or_findings as JSON {"mode":"","scope":"","postgres_version":null,"rules":[],"changes":[],"findings":[{"location":"","rule":"","evidence":"","recommendation":""}],"verification":[]}.

## Checks

- postgres_scope_identified — Name affected objects, representative inputs and known version or tooling constraints.
- rules_applied — Identify the pinned rules consulted and how they informed the SQL or findings.
- sql_evidence_reported — Record actual SQL verification, a supplied plan or the specific evidence available from source.

## Sources

- Source: supabase-postgres (supabase/agent-skills, release supabase-postgres-best-practices-v1.6.0 at 1207767388a0ffb55f21fb4e6988fee96942431d, MIT). Open <package_root>/scripts/supabase-postgres/skills/supabase-postgres-best-practices/SKILL.source.md and its selected references/.
- Changes for coexistence (ADR-0017): MCoder owns the invocation and output handoff. The rules retain the original impact order, SQL examples and conditions.
