---
id: "redis-engineering"
role: "redis-specialist"
when: "—"
after: []
reads: ["library_documentation"]
outputs: ["redis_changes_or_findings"]
checks: ["redis_workload_identified","redis_guidance_applied","redis_evidence_reported"]
intents: [{"id":"data.redis","description":"Design, configure or review Redis data types, cache keys, client connections, batching, scans, blocking calls, RESP3 client caching and timeouts. Starts also from the symptom: Redis calls that time out, a client blocked by a long command, or connection errors under load.","excludes":["Redis Search, clustering, provisioning, semantic cache or agent memory as standalone requests.","Non-Redis cache or database work."]}]
tools: [{"name":"file-access","purpose":"Read or edit the requested Redis client, configuration and data-model code.","required":true},{"name":"shell","purpose":"Run the repository's focused client or Redis test when available and authorized.","required":false}]
hooks: []
conflicts: []
---
<!-- Modified by Mukade; see LICENSES and NOTICE.md. -->

# Redis Engineering

## Behavior

1. Identify Redis version and deployment, the client library, read and write patterns, key population and concurrency assumptions that affect the requested change. Reuse version-specific Context7 evidence when present.
2. For data modeling and key structure, read redis-core and its matching references. For pooling or multiplexing, timeouts, command batching, scans, blocking commands and client-side caching, read redis-connections and only the relevant references. Apply both when access pattern and client behavior interact. The original source controls its conditions, including when a batch needs atomicity and when caching or blocking calls are unsuitable.
3. Implement or review the requested Redis behavior. Explain where project constraints affect the recommendation. Pass the selected data structure, client semantics and assumptions to a complementary language implementation or review only when that step is needed.

## Output handoff

Record redis_changes_or_findings as JSON {"mode":"","scope":"","client":"","workload":"","rules":[],"changes":[],"findings":[{"location":"","evidence":"","recommendation":""}],"verification":[]}.

## Checks

- redis_workload_identified — Record access patterns, concurrency and any version-dependent requirements.
- redis_guidance_applied — Name the relevant original sections and how the work satisfies their conditions.
- redis_evidence_reported — Return relevant test or source evidence and the unverified limits.

## Sources

- Source: redis (redis/agent-skills@74708dab4b3f81a9845803c3f642a4f7d443af69, MIT). Open <package_root>/scripts/redis/skills/redis-core/SKILL.source.md or <package_root>/scripts/redis/skills/redis-connections/SKILL.source.md and their selected references/.
- Changes for coexistence (ADR-0017): the coordinator chooses which method to open. For pipeline atomicity, use the redis-connections guidance directly and the official Redis transaction documentation it relies on. The selected redis-core file has no transaction section.
