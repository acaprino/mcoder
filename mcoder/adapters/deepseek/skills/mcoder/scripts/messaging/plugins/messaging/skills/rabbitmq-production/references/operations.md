# Operations and performance

Use [incident checks](troubleshooting.md) for unexplained regressions. For tuning, define an objective and measure a baseline before changing anything. Sizing suggestions are starting points for a workload. Confirm limits in the effective configuration and [production checklist](https://www.rabbitmq.com/docs/production-checklist).

## Run a controlled comparison

1. **Define success.** Set an application target for sustained successful work per second and end-to-end tail latency. Agree on limits for errors, redelivery, backlog age, memory and disk. Keep durability and acknowledgement semantics unchanged.
2. **Record the baseline.** Fix broker and client versions, queue type, replica count, payload distribution, publish rate, consumer work and concurrency, topology, hardware, warm-up and sample duration. Record load-generator utilization. Avoid benchmarking on live traffic without authorization.
3. **Locate the delay.** Compare publisher confirm p95/p99, queue age, consumer processing p95/p99 and end-to-end latency over the same interval. Record queue ingress, deliveries, acknowledgements, ready and unacked counts, redeliveries, CPU, RSS, disk latency and network saturation.
4. **Change one variable.** Repeat the baseline and candidate under equivalent load. For example, try per-consumer prefetch 16 and 32 with unchanged worker count. Report measured differences and variability. If acknowledgements stay flat while unacked memory grows, restore 16 and profile the handler or downstream store.
5. **Stop and revert** on breached guardrails, new alarms, loss or growing backlog age. Restore the prior setting, drain safely and verify recovery against the original baseline. Keep a change only when improvements survive repeated runs.

## Capacity and monitoring

- Estimate payload bandwidth per direction as rate × mean bytes × 8. At 20,000 messages/s of 6,000 bytes, ingress is 960 Mbit/s before framing, TLS, replication, fan-out and retries. Size each busy link and leave failure headroom.
- For a stable queue without drops or retries, drain time ≈ ready messages / (successful completions per second − arrivals per second). A non-positive denominator means the queue cannot drain under that load. Include in-flight work when material.
- Set memory watermarks within the effective container limit, with headroom for bursts and recovery. Base the disk alarm on sustained write volume, retention, replica catch-up and time to intervene. Track file descriptors against the OS limit, connection churn, Erlang processes and channel counts.
- With [Prometheus](https://www.rabbitmq.com/docs/prometheus), start with aggregate metrics at a sustainable interval such as 30 seconds. Add targeted queue detail where needed. Compare sustained rates and remaining capacity to service objectives. Alert on unexplained unroutable drops even when queue depth is zero.
- For application traces, propagate a trace context across publish and processing. Record timestamps for publish, broker confirm, handler start and durable completion. Align clocks before attributing cross-host latency.

## Queue and replica costs

- A single queue can become a serialization point. Check leader distribution and per-node resource use before partitioning. Sharding changes ordering and adds routing work.
- [Quorum queues](https://www.rabbitmq.com/docs/quorum-queues) consume disk throughput, network, per-message index memory and Raft log buffers. Check the configured WAL, replica count, queue cardinality and recovery load. Validate leader balance and actual membership after node changes. Rebalancing leaders and moving replicas solve different problems.
- [Streams](https://www.rabbitmq.com/docs/streams) apply retention to whole segments and retain at least one segment. Allow space for the active segment, replicas and slow readers. Measure consumer offset lag separately from work-queue depth.
- Use bounded per-consumer prefetch. A rough latency-hiding starting point for serial work is 1 + round-trip time / mean handler time, rounded up. Validate client memory, fairness and crash redelivery cost under realistic payloads.

## Probes

Keep frequent probes cheap. Add `check_running`, `check_local_alarms`, `check_port_connectivity` or `check_virtual_hosts` only for the question each check answers. Avoid restarting nodes in response to a transient resource alarm. The legacy `/api/aliveness-test` is a no-op from 4.1. Use [targeted checks](https://www.rabbitmq.com/docs/monitoring) and independent end-to-end monitoring.
