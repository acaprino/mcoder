# RabbitMQ topology and high availability

Sketch the producer, exchange type, binding keys, queues, replica placement and competing consumers. Identify the unit of ordering, who needs an independent copy, how long data must survive and what happens if a node or downstream service fails.

```text
publisher -- order.created --> orders (topic)
                               |-- order.*       --> fulfillment --> workers A and B
                               |-- order.created --> receipts    --> mailer
```

Both queues receive matching events. Workers A and B compete for deliveries from one queue. Specify an unroutable path and a bounded failure path for each consumer group. See [delivery patterns](patterns.md).

## Exchange types
- **direct** - Route to each queue with an exact binding key match.
- **topic** - Match routing key segments with wildcards `*` and `#`.
- **fanout** - Broadcast to every bound queue.
- **headers** - Match message headers when the routing key is insufficient.
- **x-consistent-hash** - Use the consistent hashing plugin for key affinity.
- **x-local-random** - Route RPC requests to a [random local queue](https://www.rabbitmq.com/docs/local-random-exchange).
- **x-modulus-hash** - moved into core in 4.3 (previously the sharding plugin)


A queue can bind to several exchanges. An exchange-to-exchange binding can layer routing rules. An alternate exchange receives otherwise unroutable messages. Inspect its bindings before interpreting an absence of mandatory returns.

## Queue selection

| Workload | Candidate | Verify |
| --- | --- | --- |
| Durable replicated work | Quorum queue | Majority availability, publisher confirms, bounded retries, consumer idempotency, disk and network budget |
| Exclusive replies or short-lived client state | Classic queue | Node loss is acceptable, cleanup and reconnect behavior, version rules on transient queues |
| Replay, long retention or many independent readers | Stream or partitioned super stream | Retention and lag, consumer offsets, ordering per partition, client protocol support |
| Priority-sensitive work | Separate queues with reserved capacity or supported priority levels | Starvation risk and work already in flight, cost of each level and effective prefetch |

Classic queues are unreplicated in 4.x. Classic mirroring was removed in 4.0. Quorum queues use Raft. In 4.3 they support 32 strict priority levels and optional delayed retry. Older series differ. For classic priority queues keep `x-max-priority` small. Streams retain an append-only log. Plan explicit retention, offsets and failed-record handling instead of assuming queue TTL, priorities or dead lettering.

Avoid a queue per message. For competing workers, begin with a shared queue and bounded per-consumer prefetch. For strict order, account for multiple publishers, concurrency, retries and redeliveries. Consider key-based partitioning and a single active consumer per partition with sequential processing.

## Cluster and failure domains

- Distribute an odd number of voting replicas across independent failure domains. Three replicas tolerate one unavailable voter. Check each queue or stream's actual membership as well as the metadata quorum. Adding a cluster node alone does not establish a new replica on it.
- Identify the discovery mechanism (static, DNS or provider plugin) and stable node identity. Khepri became the default for new 4.2 clusters and the only metadata store in 4.3. Legacy partition handling settings cannot restore quorum.
- Across unreliable WAN links, consider separate clusters. Federation forwards messages based on demand. A Shovel transfers messages between configured endpoints. Inspect loops, acknowledgement mode, retry and duplicates on the bridge.
- Prefer policies for mutable TTL, length, overflow and dead-letter settings when supported. Review existing queue arguments and operator policies before proposing changes. A redeclaration with incompatible immutable arguments can close the channel. Plan a migration for queue type changes.

## Protocol and message contract

- AMQP 0-9-1 uses routing keys, exchange bindings, `delivery_mode=2` for persistent messages, per-consumer QoS and publisher confirms. Use a mandatory return handler for routing feedback.
- AMQP 1.0 uses settlement and outcomes. Set the durable header explicitly. Check client support before relying on SQL filters on streams or Direct Reply-To.
- MQTT 5 uses the MQTT plugin. Confirm session lifetime, packet limits, topic mapping, QoS and any WebSocket listener. STOMP also uses a plugin. Check protocol conversions at each bridge.
- The stream protocol provides offset-based reads and client-side partitioning options. Confirm advertised addresses are reachable by clients.

Consult [exchanges](https://www.rabbitmq.com/docs/exchanges), [queues](https://www.rabbitmq.com/docs/queues), [quorum queues](https://www.rabbitmq.com/docs/quorum-queues), [streams](https://www.rabbitmq.com/docs/streams), [clustering](https://www.rabbitmq.com/docs/clustering) and [protocols](https://www.rabbitmq.com/docs/protocols).
