# Delivery patterns

These ten patterns use pseudocode. Confirm the actual protocol, client version and failure semantics before translating them into code. AMQP 0-9-1 terminology below uses publisher confirms, mandatory returns and consumer acknowledgements.

## Publisher confirms

For durable work, combine durable topology, persistent messages and confirms. Register the return and confirm handlers **before** sending. Track the channel publish sequence separately from the durable event ID.

```text
enable_confirms(channel)
register_return_handler(match_attempt_by_message_id)
track_publish_sequence(channel, event.id)
publish(exchange="orders", routing_key="order.created", body=event,
        mandatory=true, properties={delivery_mode: 2, message_id: event.id})
outcome = await_return_and_confirm_outcome_with_timeout()
```

A mandatory unroutable publish produces a return before its confirm. A positive confirm can accompany a return. Correlate both outcomes with the same publish attempt and handle asynchronous or batched confirms correctly. Avoid overlapping attempts sharing a correlation key. A fallback exchange or a wrong binding can route elsewhere without a return. Verify the intended path separately.

Handle nacks explicitly. On timeout or disconnect the outcome may be unknown. Retry with the same logical event ID, bounded backoff and an idempotent consumer. A publisher confirm says nothing about a consumer's work. See [confirms](https://www.rabbitmq.com/docs/confirms) and [reliability](https://www.rabbitmq.com/docs/reliability).

## Consumer acknowledgement

Use manual acknowledgement on the delivery channel after successful processing. Bound prefetch per consumer. If the consumer crashes after commit but before ack, expect redelivery. Acknowledge only completed deliveries when batching. A reject without requeue can discard a message if the dead-letter exchange (DLX) or routing is absent.

## Bounded retry and parking

Classify transient and permanent failures. Cap attempts and elapsed time. Park permanent failures and exhausted retries with the event ID, reason and attempt history. Alert and define an authorized replay path. Avoid immediate requeue loops.

- On [quorum queues](https://www.rabbitmq.com/docs/quorum-queues) from 4.3, check native delayed retry settings and the return type. With `basic.nack(requeue=true)` the delivery count may never advance. Verify the actual client operation and policy before relying on delivery limits.
- For fixed TTL tiers, declare a direct exchange `retry` with keys `5s`, `30s` and `5m` bound to three distinct queues. Give them queue-level TTLs of 5000, 30000 and 300000 ms, no consumers, and a DLX of `work.exchange` with dead-letter routing key `work` bound to the work queue. Use a separate bound route for parking.

```text
on_failure(event, cause):
    if permanent(cause) or event.attempt >= 3:
        destination = ("failures", "park")
    else:
        destination = ("retry", ["5s", "30s", "5m"][event.attempt])
    result = publish_with_confirm_and_return_handling(destination, event.with_attempt(event.attempt + 1))
    if result.confirmed and not result.returned:
        ack_original_on_delivery_channel()
    else:
        pause_and_recover_without_acking_original()
```

A static DLX cannot select a new tier on each failure. Start at attempt zero, keep the same event ID and account for a crash between republish and ack. Use a durable retry record if the retry budget must survive duplicate deliveries. Inspect `x-death` grouped by reason and queue.

Expiry forwards through a **second** hop. Default dead lettering can lose messages. For at-least-once transfer from a supported quorum source, check `dead-letter-strategy=at-least-once`, `overflow=reject-publish`, the DLX, bindings and available target capacity. Validate by isolating the target in a test deployment. Mixed per-message expirations can wait behind longer-lived messages at the head. See [TTL](https://www.rabbitmq.com/docs/ttl) and [dead lettering](https://www.rabbitmq.com/docs/dlx).

## Idempotent consumer

A producer can retransmit an event after losing a confirm. A fresh publish can arrive with `redelivered=false` even if its business effect has already happened. Use a stable event ID across retries and a uniqueness constraint scoped to the consumer and event on **every** delivery.

```text
require_valid_event_id(event)
transaction:
    first = insert_if_absent(processed_events, unique_key=(consumer_name, event.id))
    if first:
        apply_business_change(event)
commit
ack_on_delivery_channel()
```

Roll back both writes on failure. Never acknowledge a failed commit. Protect external side effects with a supported idempotency key or a transactional outbox and reconciliation. Retain the key for the full replay window. An order ID alone can collapse distinct events for that order.

## Transactional outbox

```text
transaction:
    update_business_state()
    insert_outbox(event_id, exchange, routing_key, body)
commit

for row in claim_pending_rows_with_expiring_lease():
    outcome = publish_persistent_and_mandatory_with_confirms(row, message_id=row.event_id)
    if outcome.confirmed and not outcome.returned:
        mark_published(row)
    else:
        record_failure_and_schedule_bounded_recovery(row)
```

A relay crash after confirmation and before marking the row published can repeat an event. Preserve its ID. Track outbox age and stranded leases. Handle unroutable rows separately from transient failures.

## Claim Check

For large payloads, store an immutable object first. Publish a reference, content type, size and digest through the reliable path. Check integrity and access at fetch time. Keep the object available through retries and replay. Clean up orphan objects only after reconciliation. Avoid credentials in the message.

## RPC

Create the callback consumer before publishing. Send `reply_to` and a unique `correlation_id`, echo that ID on replies, enforce a deadline and handle late or duplicate responses. A timeout does not imply the server did nothing. Use an idempotency key for retried effects. [Direct Reply-To](https://www.rabbitmq.com/docs/direct-reply-to) trades away durable replies. Use a real durable response queue when replies must survive disconnects.

## Connection management

Prefer long-lived [connections](https://www.rabbitmq.com/docs/connections), separate publish and consume connections where flow control can stall acknowledgements, and channels owned according to client concurrency rules. Negotiate heartbeats. Use bounded exponential backoff with jitter for transient disconnects. Stop on configuration or credential errors. Check whether the client already recovers topology, subscriptions and confirms before adding recovery logic.

## Streams

For [streams](https://www.rabbitmq.com/docs/streams), checkpoint only completed work. On single-active-consumer takeover, resume each partition at the next unprocessed offset using the client's offset convention. Reconcile retention gaps. Choose checkpoint frequency against replay cost, and make processing idempotent. Inspect filter values client-side when using probabilistic filters. A super stream partitions order by key.

## Topic routing

Bind on segments separated by dots. Use `*` for exactly one segment and `#` for zero or more.

```
queue.bind("error-alerts", exchange="logs", routing_key="*.error")
```

- `logs.*` matches `logs.info`, `logs.error` (one word)
- `logs.#` matches `logs.info`, `logs.error.auth` (any number of words)
- `*.error` matches `logs.error`, `app.error`
- `#` matches everything (catch-all)
