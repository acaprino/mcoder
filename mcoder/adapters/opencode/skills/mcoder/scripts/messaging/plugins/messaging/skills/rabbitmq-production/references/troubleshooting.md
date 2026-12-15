# Incident checks

Start with the exact symptom, first affected time including timezone, recent change, deployment, node, vhost, queue and client. Compare two samples from the same interval with a known healthy period. Keep application logs, queue counters and node metrics on the same clock. A single queue depth gives no rate.

## Read the smallest useful slice

Use existing telemetry first. These examples assume a configured CLI targeting the affected node and an authorized operator. Check the installed help, substitute the actual vhost and prefer a single queue's management page for a large vhost. CLI listing commands can be expensive.

```sh
rabbitmq-diagnostics ping
rabbitmq-diagnostics check_running
rabbitmq-diagnostics check_local_alarms
rabbitmqctl cluster_status
rabbitmqctl list_queues -p "$VHOST" name type messages_ready messages_unacknowledged consumers
rabbitmqctl list_bindings -p "$VHOST" source_name destination_name routing_key
```

`ping` tests node reachability from the CLI. It cannot prove the application's credentials, listener or route work. For a known queue, the management API exposes `GET /api/queues/{vhost}/{name}`. Encode each path component separately, including `%2F` for the root vhost. Use an authenticated, read-only client over TLS. Avoid posting raw definitions or payloads. Fetching messages can change delivery state even with requeue.

## Choose a check that distinguishes causes

| Observed symptom | Check and interpretation |
| --- | --- |
| Publisher blocked or confirms slowing | Compare blocked events against memory and disk alarms on **all** nodes. An alarm on a peer can block publishing across the cluster. Without alarms, inspect connection flow state, disk latency, replica lag and the client's outstanding confirms. |
| Ready count rising | Compare arrival, delivery and acknowledgement rates for this queue. Zero consumers points to registration, access or recovery. With active consumers, compare unacked work to credit and inspect handler throughput before increasing concurrency. |
| Unacknowledged work stuck | Compare per-consumer prefetch and active workers with handler duration and downstream errors. A saturated credit window and idle handlers suggest missing acknowledgements or a stalled client. Busy handlers suggest slow work. Increasing prefetch can increase the backlog in memory. |
| Positive confirm, missing message | Trace a redacted event ID from exchange and vhost through bindings, routing key, mandatory returns, alternate exchange and intended queue. Check expiry, length limits, dead lettering and delivery history. A consumer may already have removed it. A confirm alone cannot settle this. |
| Reconnects or channel closures | Use the first close reason on both ends. Separate DNS/TCP, listener, TLS trust and hostname, authentication and vhost authorization. A channel-only failure can mean a conflicting declaration, unknown exchange or acknowledgment on another channel. |
| Dead letters or duplicates | Inspect death reasons by queue, delivery attempts and application retry records. Compare publisher timeouts to consumer crashes between commit and ack. Use [delivery patterns](patterns.md) to bound retries and identify duplicate effects. |
| Memory, disk or descriptor growth | Correlate ready bytes, unacked deliveries, stream retention, temporary replica catch-up, connection and channel churn with node limits. Check if alerts preceded the backlog or followed it. |
| Unhealthy node or stalled replicas | Compare membership, partitions, leaders and online replicas for affected queues and streams. A healthy cluster majority can coexist with a missing queue majority. Stop maintenance if another outage would break quorum. |

## Close the incident

Report the observed values and interval, likely cause, competing explanation and the check that would rule one out. Propose a reversible mitigation. For backlog recovery, verify acknowledgements exceed incoming work over a representative window, oldest work gets younger and returns, drops and redeliveries do not spike. A falling depth alone could mean expiry or loss.

Sources include [monitoring](https://www.rabbitmq.com/docs/monitoring), [resource alarms](https://www.rabbitmq.com/docs/alarms), [flow control](https://www.rabbitmq.com/docs/flow-control), [HTTP API](https://www.rabbitmq.com/docs/http-api-reference) and [rabbitmqctl](https://www.rabbitmq.com/docs/man/rabbitmqctl.8).
