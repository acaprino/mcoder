# Versions and upgrades

Identify the **exact source and target** releases, Erlang/OTP per node, enabled feature flags, metadata store, queue types, client libraries, plugins and deployment owner. Record when you checked the [support table](https://www.rabbitmq.com/release-information), [upgrade matrix](https://www.rabbitmq.com/docs/upgrade), [Erlang compatibility](https://www.rabbitmq.com/docs/which-erlang) and both releases' notes. Keep the path unverified if any required combination is unknown.

## Rehearse the change

1. **Inventory.** Inspect `rabbitmqctl cluster_status`, `rabbitmqctl list_feature_flags`, `rabbitmq-plugins list -e`, deprecated features in use, replica health and active alarms. Verify available space and capacity while a node is out. Save baseline delivery, latency and resource metrics.
2. **Choose a path.** For each hop, check supported coexistence, plugins, clients and required flags. For example, the upgrade matrix routes 4.1.x through 4.2.x before a rolling move to 4.3.x or 4.4.x. Verify the exact patches. Use a separate target cluster for unsupported mixed versions or a required reversible cutover.
3. **Prove recovery.** Back up configuration, enabled plugins, access material, certificates and definitions securely. Definitions contain sensitive metadata and **exclude messages**. Decide how to drain, replay or back up message data separately. Follow [backup and restore](https://www.rabbitmq.com/docs/backup) for stopped-node consistency, original node names and storage layout. Rehearse a restore in isolation and validate topology, access, representative messages and replay offsets.
4. **Agree on stop conditions.** Define who can stop the rollout, allowable degradation, recovery time and tolerated data loss. Document the last reversible point before enabling flags or changing data formats. Feature flags can be irreversible. An in-place binary downgrade is not a recovery plan.

## Execute only within the approved window

- Meet prerequisites on the source cluster, including required stable flags. Explicitly approve irreversible transitions. Before **each** rolling stop, check `rabbitmq-diagnostics check_if_node_is_quorum_critical` on the target node and whether remaining nodes can carry the load. Stop on failure or uncertainty.
- Upgrade one node at a time following the target release procedure. Wait for rejoin, replica catch-up, quorum and healthy clients. Compare alarms, confirm latency, returns, redeliveries and queue age to baseline. Pause on regression before touching another node.
- For blue-green, rehearse client cutover, drain or bridge old messages and prevent loops. Decide how to handle writes accepted on the new cluster before switching clients back. Verify duplicates, offsets and any ordering constraint.
- After all nodes converge, verify required post-upgrade flags and their compatibility implications. Verify end-to-end publish, route, durable processing and acknowledgement on an authorized test path. Monitor through a representative traffic window.
- On failure, stop changes and preserve evidence. Use the rehearsed recovery route, such as a controlled cutback with reconciled writes or restoration into a compatible environment.

## Compatibility notes from the original 4.x guide

These are historical landmarks. Confirm applicability against the installed series.

- **4.0** removed classic mirroring. [Migrate mirrored queues](https://www.rabbitmq.com/docs/3.13/migrate-mcq-to-qq) before crossing that boundary. Quorum queues introduced a default delivery limit of 20. Inspect configured overrides, actual failure counting and dead-letter routes.
- **[4.1](https://www.rabbitmq.com/blog/2025/04/15/rabbitmq-4.1.0-is-released)** introduced stream property filters for AMQP 1.0 and rabbitmqadmin v2. Replace legacy aliveness checks with targeted probes.
- **[4.2](https://github.com/rabbitmq/rabbitmq-server/blob/main/release-notes/4.2.0.md)** made Khepri the default on new clusters, added AMQP 1.0 SQL filtering and Direct Reply-To support. Check durable headers and dashboard metric changes.
- **[4.3](https://github.com/rabbitmq/rabbitmq-server/blob/main/release-notes/4.3.0.md)** requires Khepri. Review legacy queue declarations, global QoS, transient non-exclusive queues, unsupported plugins and old partition settings. Check the new quorum delivery counting, delayed retry and priority semantics in [patterns](patterns.md).
- **Later targets** require their own release notes. Do not extrapolate compatibility or support dates from these examples.

## Clients and Kubernetes

Use the [client directory](https://www.rabbitmq.com/client-libraries/amqp-client-libraries) and actual lockfile to match the protocol and supported runtime. Java, .NET and Python clients for AMQP 1.0 have different APIs from their AMQP 0-9-1 counterparts. Verify recovery, confirms or settlement, heartbeats, TLS and connection behavior during failover. For .NET client v7 check the [async migration guide](https://github.com/rabbitmq/rabbitmq-dotnet-client/blob/main/v7-MIGRATION.md).

With the [Kubernetes Cluster Operator](https://www.rabbitmq.com/kubernetes/operator/install-operator), verify [operator releases](https://github.com/rabbitmq/cluster-operator/releases), CRDs, image and Kubernetes compatibility, probe behavior, certificate management, disruption budgets and persistent volumes. Coordinate reconciliation so a second rollout cannot overlap the first. Change the managed specification, leaving generated pods under operator control.
