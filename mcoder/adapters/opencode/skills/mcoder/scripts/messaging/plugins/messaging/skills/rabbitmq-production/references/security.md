# Security

Establish the trust boundary, listeners, vhost, authentication backend and protocol. Use the [production checklist](https://www.rabbitmq.com/docs/production-checklist), [access control](https://www.rabbitmq.com/docs/access-control) and [TLS guide](https://www.rabbitmq.com/docs/ssl) for the deployed version. Share only redacted metadata.

## Bootstrap and identity

- Provision and verify named administration and application accounts with a recovery path before retiring defaults. Keep the default guest account restricted to loopback until removed. Use a separate identity per application and environment.
- Restrict management, metrics, distribution and CLI access to intended networks and identities. Inspect protocol-specific anonymous or fallback authentication options. Avoid shared administrator credentials.
- Keep secrets, Erlang cookies, private keys, raw definitions and credential-bearing URLs out of source, logs and chat. Protect encrypted backups and rotate compromised material. Test clients through a rotation before revoking old credentials.

## Virtual hosts and topic permissions

Use a distinct vhost per isolation boundary. Authorize the required operations on specific names. The vhost permission triple is configure, write and read. Pre-provision topology separately when an application only publishes or consumes.

For example, these **proposed** rules assume a predeclared `orders.events` exchange and `orders.jobs` queue. Review existing grants first. `set_permissions` replaces that user's grants on the vhost.

```sh
rabbitmqctl set_permissions -p orders publisher-app '^$' '^orders\.events$' '^$'
rabbitmqctl set_permissions -p orders consumer-app '^$' '^$' '^orders\.jobs$'
```

Account for declarations, bindings, dead lettering and recovery when the client performs them. For topic routing, review `set_topic_permissions` in addition to base permissions. Verify publish and subscription checks for the chosen protocol and backend. Test both an allowed operation and a denied cross-tenant operation in an authorized test environment. Keep the previous grants for rollback.

Management tags and resource access are separate. Grant only the monitoring visibility required. Avoid broad read permission on queues when only metrics are needed.

## TLS and authentication failures

1. Confirm the application endpoint, expected protocol and listener, DNS result, system time and termination point (broker, proxy or load balancer).
2. Inspect the certificate chain, expiry, SAN hostname, SNI and trusted CA on the failing path. For mutual TLS, verify the client certificate, peer verification settings and identity mapping separately.
3. Distinguish a failed handshake from login refusal and later vhost or resource denial. Compare the first client and server errors. Keep peer and hostname verification enabled.
4. Stage certificate changes with trust overlap where appropriate. Verify reconnects and the intended failure cases before retiring old trust. Where TLS is mandatory, close plaintext paths after testing clients and probes.
