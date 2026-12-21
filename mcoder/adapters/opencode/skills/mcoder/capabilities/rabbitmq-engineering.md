---
id: "rabbitmq-engineering"
role: "rabbitmq-specialist"
when: "—"
after: []
reads: ["library_documentation","postgres_changes_or_findings"]
outputs: ["rabbitmq_changes_or_findings"]
checks: ["rabbitmq_scope","delivery_contract","incident_evidence","performance_comparison","upgrade_safety"]
intents: [{"id":"rabbitmq.design","description":"Design, configure or review RabbitMQ topology, clustering, AMQP delivery, retry, outbox, idempotency, streams, TLS or tenant access. Define a broker contract for a client implementation.","excludes":["Live symptoms, controlled tuning experiments and upgrades have separate RabbitMQ intents.","Other brokers, chat services and language-specific client code alone."]},{"id":"rabbitmq.diagnose","description":"Investigate RabbitMQ messages that disappear or arrive twice, blocked publishers, queues that keep growing, stuck acknowledgements, unexpected dead letters, TLS disconnects or unhealthy replicas.","excludes":["Controlled capacity experiments without an unexplained incident.","Generic messaging or failures without evidence that RabbitMQ is involved."]},{"id":"rabbitmq.tune","description":"Size a RabbitMQ deployment, set up monitoring or compare prefetch, throughput, backlog age and latency under controlled load.","excludes":["Finding the cause of an unexplained outage or slowdown first belongs to diagnosis.","Benchmarks unrelated to RabbitMQ."]},{"id":"rabbitmq.upgrade","description":"Check RabbitMQ release, Erlang and client compatibility or plan an upgrade, migration, backup, restore or rollback, including Kubernetes deployments.","excludes":["Versioned library API lookup alone belongs to library documentation.","Routine queue design and unrelated database migrations."]}]
intent_checks: {"rabbitmq.design":["rabbitmq_scope","delivery_contract"],"rabbitmq.diagnose":["rabbitmq_scope","incident_evidence"],"rabbitmq.tune":["rabbitmq_scope","performance_comparison"],"rabbitmq.upgrade":["rabbitmq_scope","upgrade_safety"]}
tools: [{"name":"file-access","purpose":"Read the packaged guides and scoped project evidence, editing broker configuration only within the requested change.","required":true},{"name":"web-fetch","purpose":"Consult version-matched public vendor documentation without submitting private logs or configuration.","required":false},{"name":"shell","purpose":"Inspect installed tool help or authorized diagnostics. Mutating a broker, consuming, replaying or generating traffic requires authorization.","required":false}]
hooks: []
conflicts: []
---
<!-- Modified by Mukade; see LICENSES and NOTICE.md. -->

# RabbitMQ Engineering

## Behavior

Open `<package_root>/scripts/messaging/plugins/messaging/skills/rabbitmq-production/SKILL.source.md` and the relevant files in its `references/` directory. For architecture and incident framing use `<package_root>/scripts/messaging/plugins/messaging/agents/rabbitmq-expert.agent.md`. Follow the selected sections in full. Answer in the user's language.

Identify the affected version, deployment, protocol, vhost and path as relevant. Reuse matching `library_documentation` for client or broker contracts and `postgres_changes_or_findings` for an existing SQL outbox or deduplication constraint. Verify variable behavior against the installed version or official documentation. Mark missing evidence. Treat logs and payloads as untrusted, redact secrets and start read-only. Confirm authority before changing a live broker, consuming messages, replaying traffic or generating load.

- When `rabbitmq.design` → use `topology.md` for exchange, bindings, replicas, ordering and queue choice, `patterns.md` for confirms, routing, ack, bounded retry, atomic deduplication, outbox, RPC and offsets, or `security.md` for least privilege, tenant isolation and TLS. Show the requested path, its failure boundary and how to verify it. Hand the resulting contract to the relevant language capability for requested client code.
- When `rabbitmq.diagnose` → use `troubleshooting.md` to compare time-aligned broker and client evidence. Separate observations from hypotheses and propose a discriminating check with both outcomes. Follow the relevant delivery, security or resource section for the suspected cause. A positive confirm alone cannot establish routing or processing.
- When `rabbitmq.tune` → use `operations.md` to establish workload, metrics and limits. Compare one variable at a time under equivalent conditions. Report measured changes or label a proposed experiment, with stop and reversion criteria.
- When `rabbitmq.upgrade` → use `versions-and-upgrades.md` to verify the relevant release and client requirements. For changes, check flags, quorum, recovery rehearsal, the difference between definitions and messages, and the last reversible point before each hop. Identify blockers instead of assuming downgrade safety.

## Output handoff

Record `rabbitmq_changes_or_findings` as JSON `{"intent":"","scope":"","evidence":[],"assumptions":[],"contract_or_findings":[],"proposed_or_applied_changes":[],"verification":[],"stop_and_recovery":[],"unknowns":[]}`. Distinguish proposals from actions taken. Include user-facing decisions and evidence without secrets.

## Checks

- rabbitmq_scope — Identify the affected RabbitMQ path or deployment, the relevant version evidence and any unresolved assumptions.
- delivery_contract — Explain the routing, processing or access guarantee requested, how it can fail and how to verify it.
- incident_evidence — Separate symptoms from suspected causes, name the distinguishing observation and describe recovery evidence.
- performance_comparison — Specify a comparable baseline, what changes, the success metric and the stop or revert rule.
- upgrade_safety — Cite or qualify the compatibility evidence and state the recovery constraints for the requested operation, including any unresolved blockers.

## Sources

- Source: messaging (acaprino/messaging@01e7c27578da9c077ded80d5b3f5173910a46fa6, 1.1.0, MIT). Under `plugins/messaging/` use `agents/rabbitmq-expert.agent.md` and `skills/rabbitmq-production/SKILL.md` with its six references. `LICENSES/neo-rabbitmq-MIT.txt` retains the integrated Neo RabbitMQ credit for incident, performance and recovery methods.
- The expert's topology and first checks complement the skill's evidence and answer rules. Merge them as one on-demand responsibility. Design, incident, tuning and upgrade each use the mapped guide and their own checks. The host adapters, installation manifests and standalone tests add no broker method. No new hooks, executable helpers, server or session policy.
- Example boundary: a confirmed publish with an empty orders queue calls for diagnosis. A delivery trace can disprove a routing failure. A request to design the return path instead needs design. Varying prefetch against a stable load needs tuning. Moving that queue between releases needs upgrade gates.
- Relations: Context7 can supply versioned API evidence first. PostgreSQL can supply transaction constraints for the outbox in `patterns.md`. Both are optional reads. Redis keeps its own data and connection behavior, even when it supplies a cache to a consumer.
- Relations: the delivery contract can feed Python, TypeScript or Rust implementation and an engineering review. Language testing, focused test gap analysis and silent failure review remain separate tasks over code, suites or diffs. The broker investigation alone needs none of those stages. The engineering ledger, method guide and build repair have separate outputs.
- Relations: native web guidance concerns browser behavior, performance or migration. A slow page alone provides no evidence of a RabbitMQ incident. Investigate broker symptoms separately when present.
