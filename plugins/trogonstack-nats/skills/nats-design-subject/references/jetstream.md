# NATS JetStream Subject Design

This reference covers subject patterns specific to NATS JetStream (streams, consumers, persistence, and event distribution).

**Related references**: For core subject hierarchy patterns see [patterns.md](patterns.md). For stream-level security and tenant isolation see [security.md](security.md). For common design mistakes see [anti-patterns.md](anti-patterns.md).

The configuration blocks in this reference are illustrative. Confirm field names, server support, and client behavior against the NATS server version and client library used by the deployment.

## Core NATS and JetStream

Core NATS delivers to subscribers that are connected at publish time and does not replay messages. JetStream stores messages in a stream and delivers them through stateful consumers with acknowledgements and redelivery.

Use Core NATS for request-reply and best-effort live signals. Use JetStream for replayable events and durable work. If live observers also need an event, let them subscribe to the event subject while a JetStream consumer remains the correctness path. Do not silently switch a request subject between Core NATS and JetStream.

## JetStream Subject Basics

### Streams vs Publishers

JetStream **streams** define which subjects to persist:

```nats
stream: {
  name: "orders-stream"
  subjects: ["orders.>"]              # Stream captures subjects matching this filter
}
```

This doesn't stop publishers from publishing elsewhere—streams define what JetStream captures.

### Consumer Filtering

JetStream **consumers** can further filter subjects:

```nats
stream: "orders-stream"
subjects: ["orders.>"]               # Stream captures all orders

consumer: {
  name: "order-created-consumer"
  filter_subject: "orders.created.>"  # Consumer only sees creations
}
```

**Key Insight**: Design subjects considering both stream capture and consumer filtering.

---

## Pattern 1: Simple Domain Stream

**Use when**: One retention and ownership policy covers the domain and its consumers.

**Stream Definition**:
```nats
stream: {
  name: "orders"
  subjects: ["orders.>"]              # Captures all order subjects
  max_age: 7d
  storage: file
}
```

**Subjects**:
```
orders.created.us-west.order-123
orders.shipped.us-west.order-456
orders.cancelled.us-east.order-789
```

**Consumers**:
```nats
# Consumer 1: All order events
consumer: {
  name: "all-orders"
  filter_subject: "orders.>"          # All order events
  deliver_policy: new              # Start with new messages
}

# Consumer 2: Creations only
consumer: {
  name: "order-creations"
  filter_subject: "orders.created.>"  # Creations only
}

# Consumer 3: Regional (US West)
consumer: {
  name: "us-west-orders"
  filter_subject: "orders.*.us-west.>" # All order actions in US West
}
```

---

## Pattern 2: Multi-Domain Streams (One per Domain)

**Use when**: Streams have separate retention, scaling, replication, ownership, or consumer topologies.

**Stream Definitions**:
```nats
stream: {
  name: "orders-domain"
  subjects: ["orders.>"]
  max_age: 30d                        # Keep order history long
}

stream: {
  name: "payments-domain"
  subjects: ["payments.>"]
  max_age: 7y                         # Keep payment history for 7 years
}

stream: {
  name: "inventory-domain"
  subjects: ["inventory.>"]
  max_age: 1d                         # Short retention (high volume)
}
```

**Advantages**:
- Each domain scales independently
- Retention policies per domain
- Clear separation of concerns
- Easy to troubleshoot per domain

**Consumer Patterns**:
```nats
# Cross-domain: Process orders and their payments
consumer: {
  name: "order-with-payments"
  filter_subject: "orders.created.>"  # Subscribe to orders stream
  # Then separately subscribe to payments-domain stream
}
```

---

## Pattern 3: Account-Scoped Multi-Tenant Streams

**Use when**: Multi-tenant SaaS, strict tenant isolation, account-scoped JetStream/KV, per-tenant limits, or identical stream topology across tenants.

Prefer one NATS account per tenant. Streams and KV buckets are account-scoped, so each tenant can reuse the same stream names without putting the tenant into every subject.

**Stream Naming**:
```nats
# Account: acme-corp
stream: {
  name: "orders"
  subjects: ["orders.>"]
}

# Account: startup-inc
stream: {
  name: "orders"
  subjects: ["orders.>"]
}

# Account: big-enterprise
stream: {
  name: "orders"
  subjects: ["orders.>"]
}
```

**Subjects**:
```
# Tenant A account
orders.created.us-west.order-123
payments.authorized.us-west.payment-456

# Tenant B account
orders.created.eu-central.order-789
payments.authorized.eu-central.payment-101

# Tenant C account
orders.created.us-east.order-abc
payments.authorized.us-east.payment-def
```

**Consumers (Tenant-Scoped)**:
```nats
# Tenant A account - Orders only
stream: "orders"
consumer: {
  name: "orders-consumer"
  filter_subject: "orders.>"
}

# Tenant B account - Orders only
stream: "orders"
consumer: {
  name: "orders-consumer"
  filter_subject: "orders.>"
}
```

**Advantages**:
- Complete account-level tenant isolation
- Different retention per tenant
- Different redundancy per tenant
- Native account resource limits
- Easy to add/remove tenants
- Per-tenant backups

**Scaling Considerations**:
- Use the tenant counts below as examples. Measure replica and consumer overhead against actual load and isolation needs.
- With 100 tenants and one `orders` stream each = 100 account-scoped stream instances
- With 1000 tenants = consider account placement, sharding, and account resource limits
- Use shared-account tenant prefixes only when account-per-tenant is not available

---

## Pattern 4: Event-Sourced Aggregate Streams

**Use when**: Event-sourcing, CQRS, domain-driven design.

**Subject Format**:
```
{aggregate-type}.{action}.v{version}.{aggregate-id}
```

**Stream Definition**:
```nats
stream: {
  name: "order-events"
  subjects: [
    "orders.order.created.>",         # All order creation events
    "orders.order.updated.>",         # All order updates
    "orders.order.shipped.>",         # All order shipments
    "orders.order.cancelled.>"        # All cancellations
  ]
  max_age: never                      # Audit trail, never expire
  storage: file
}
```

**Subjects**:
```
orders.order.created.v1.order-123      (1st event)
orders.order.updated.v1.order-123      (2nd event)
orders.order.shipped.v1.order-123      (3rd event)

# Version upgrade scenario
orders.order.created.v2.order-456      (v2 event)
orders.order.updated.v2.order-456
```

**Consumers**:
```nats
# Consumer 1: Rebuild aggregate from events
consumer: {
  name: "order-rebuilder"
  filter_subject: "orders.order.>"     # All order events
  deliver_policy: all                  # From the beginning
  flow_control: enable                 # Handle backpressure
  max_deliver: 3                       # Retry failed messages
}

# Consumer 2: Track completions
consumer: {
  name: "order-completions"
  filter_subject: "orders.order.shipped.>" # Shipped events only
}

# Consumer 3: Track errors
consumer: {
  name: "order-errors"
  filter_subject: "orders.order.failed.>"  # Failed events only
}
```

**Event Sourcing Benefits**:
- Full audit trail of state changes
- Can rebuild any aggregate at any point in time
- Replay events for debugging
- Events are the source of truth

---

## Pattern 5: Stream Mirror (Replication)

**Use when**: Multi-region, disaster recovery, high availability.

**Primary Stream (Region 1)**:
```nats
stream: {
  name: "orders-primary"
  subjects: ["orders.>"]
  storage: file
}
```

**Mirror Stream (Region 2)**:
```nats
stream: {
  name: "orders-replica"
  mirror: {
    name: "orders-primary"            # Mirror from primary
    domain: "us-west"                 # Primary is in US West
  }
}
```

Treat seamless failover in this example as a goal to test. Matching subjects alone cannot switch readers or restore their progress. Verify mirror lag and the last applied operation before switching. Define how consumers resume and how writes recover separately.

**Subject Behavior**:
```
Publisher publishes to: orders.created.us-west.order-123
  ↓
Primary stream captures: orders.>
  ↓
Mirror stream replicates: orders.>
  ↓
Consumers in Region 2 read from mirror

Failover:
  If primary fails → consumers switch to mirror
  Mirror stream same subject naming, seamless failover
```

---

## Pattern 6: Subject Transforms (Republish Pattern)

**Use when**: Transform events, fan-out to derived streams, normalizations.

**Source Subjects**:
```
orders.created.us-west.order-123
orders.created.eu-central.order-456
```

**Transform to Derived Stream**:
```nats
stream: {
  name: "orders-raw"
  subjects: ["orders.>"]
}

stream: {
  name: "orders-by-region"           # Derived stream
  subjects: ["orders-by-region.>"]   # Disjoint from orders.>
}

consumer: {
  name: "transform-by-region"
  filter_subject: "orders.created.>" # Source
  deliver_subject: "transform.orders.input"  # Concrete push destination outside orders.>
}
```

**Transform Flow**:
```
Input: orders.created.us-west.order-123
  ↓ consumer delivers to transform.orders.input
Transform service publishes: orders-by-region.us-west.created.order-123

Input: orders.created.eu-central.order-456
  ↓ consumer delivers to transform.orders.input
Transform service publishes: orders-by-region.eu-central.created.order-456
```

A push consumer delivery subject is a concrete subject. Wildcards and `{region}` placeholders do not transform a delivery subject. Use a server-supported stream subject transform for the target server version or perform the transform in a service that publishes the derived subject. Keep the delivery subject and the derived subjects outside the source stream filter. A delivery subject inside the filter forms a cycle, and a derived subject inside the filter is stored again in the raw stream.

**Use Cases**:
- Normalize subject hierarchies
- Fan-out to multiple derived streams
- Create read models
- Prepare data for analytics

---

## Pattern 7: Multi-Tenant Stream Isolation

**Scenario**: SaaS with strict tenant isolation and a repeated stream topology per tenant.

**Stream Design**:
```nats
# Recommended: same stream names in separate tenant accounts
# Account: acme-corp
stream: {
  name: "orders"
  subjects: ["orders.>"]
}

# Account: startup-inc
stream: {
  name: "orders"
  subjects: ["orders.>"]
}

# Fallback: one shared account with tenant-prefixed subjects
stream: {
  name: "all-tenants"
  subjects: [
    "acme-corp.>",
    "startup-inc.>",
    "big-enterprise.>"
  ]
}
```

**Consumer (Recommended)**:
```nats
# Connected to account acme-corp
stream: "orders"
consumer: {
  name: "order-created"
  filter_subject: "orders.created.>"
}
```

**Consumer (Fallback)**:
```nats
stream: "all-tenants"
consumer: {
  name: "acme-orders"
  filter_subject: "acme-corp.orders.>"   # Filter by tenant prefix
}
```

**Recommendation**: Account-scoped streams are better:
- Account-level isolation
- Native account limits
- Same stream/KV names per tenant account
- Different retention per tenant
- Better disaster recovery and account movement

Use the shared-account fallback only when NATS Accounts are not available or when a platform projection intentionally combines tenants.

---

## Retention Policies by Domain

Different domains need different retention:

```nats
# Financial (long retention)
stream: {
  name: "payments-stream"
  subjects: ["payments.>"]
  max_age: 7y                         # 7 year audit requirement
}

# Orders (medium retention)
stream: {
  name: "orders-stream"
  subjects: ["orders.>"]
  max_age: 90d                        # 90 days, then archived
}

# Metrics/Telemetry (short retention)
stream: {
  name: "telemetry-stream"
  subjects: ["devices.telemetry.>"]
  max_age: 24h                        # High volume, 1 day only
  max_bytes: 100gb                    # Also limit by size
}

# Audit (never expire)
stream: {
  name: "audit-stream"
  subjects: ["_audit.>"]
  max_age: never                      # Never delete audit logs
}
```

---

## High-Volume Subject Design (IoT)

**Challenge**: Device telemetry generates high event volume with high-cardinality device IDs.

**Subject Design**:
```
devices.telemetry.{region}.{device-id}.{metric}
devices.telemetry.us-west.sensor-456.temperature
devices.telemetry.us-west.sensor-789.humidity
```

**Stream Strategy**:
```nats
# One stream per region (separate load)
stream: {
  name: "telemetry-us-west"
  subjects: ["devices.telemetry.us-west.>"]
  max_bytes: 500gb                    # Limit stream size
  discard_policy: new                 # Drop oldest if full
}

stream: {
  name: "telemetry-eu-central"
  subjects: ["devices.telemetry.eu-central.>"]
  max_bytes: 500gb
}
```

**Consumer Strategy**:
```nats
# Consumer 1: Temperature metrics only
consumer: {
  name: "temp-aggregator"
  filter_subject: "devices.telemetry.us-west.*.temperature"
}

# Consumer 2: Specific device
consumer: {
  name: "sensor-456-monitor"
  filter_subject: "devices.telemetry.us-west.sensor-456.>"
}

# Consumer 3: All metrics (aggregation)
consumer: {
  name: "all-metrics-stream"
  filter_subject: "devices.telemetry.us-west.>"
}
```

**Scaling Tactics**:
- One stream per region (not global)
- Consumer per metric type
- Aggressive retention (1-7 days)
- Size limits to force data aging

---

## Consumer Ordering Considerations

Stream sequence records the order in which the stream stored messages across all its subjects. A filter such as `orders.*.order-1` selects matching messages. The ID alone gives no guarantee about the order in which concurrent publishers submit them or workers finish processing them.

Test the ordering assumptions in these examples with a single reader replaying from the start. An aggregate ID selects a history. The insertion order shown depends on how the publisher submitted the changes.

**Subject Order Matters for Message Ordering**:

```nats
Stream subjects: "orders.>"

Message 1: orders.created.us-west.order-1
Message 2: orders.shipped.us-east.order-2
Message 3: orders.created.us-east.order-3

Consumer reads in order: 1, 2, 3
(Subjects are different, so ordering by receipt time)
```

**For Aggregate Ordering Use Aggregate ID**:
```nats
Subjects with aggregate ID: orders.{action}.{order-id}

orders.created.order-1
orders.updated.order-1      ← Same order-id, maintains ordering
orders.shipped.order-1

Consumer: filter_subject: "orders.*.order-1"
Reads in insertion order: created → updated → shipped
```

### Compare the filters during replay

For example, suppose a stream capturing `orders.>` stores these publications in the order shown.

```yaml nats-subjects
- kind: stream
  subjects:
    - orders.>
- kind: publish
  subjects:
    - orders.created.us-west.order-1
    - orders.shipped.us-east.order-2
    - orders.created.us-east.order-3
    - orders.created.order-1
    - orders.updated.order-1
    - orders.shipped.order-1
- kind: consumer
  subjects:
    - orders.*.order-1
    - orders.*.*.order-1
```

An unfiltered replay starts with the regional messages in stream sequence 1, 2, 3. Compare the filters separately. The shorter filter matches sequences 4, 5, 6. The regional filter matches only sequence 1 because each `*` consumes exactly one token. A missing stream sequence in a filtered replay can simply belong to another subject.

If updates must apply in business order, define who assigns the revision and how the consumer handles duplicates, gaps and late deliveries. Test a delayed update while the next revision is available.

---

## Message Headers and Metadata

**Don't Put Everything in Subject—Use Headers**:

```nats
Subject: orders.created.us-west.order-123
Headers:
  X-Correlation-Id: abc-123-def
  X-User-Id: user-456
  X-Tenant-Id: acme-corp
  X-Timestamp: 2026-01-24T12:34:56Z
Payload: { orderId: "order-123", total: 99.99, ... }
```

**Benefits**:
- Subject stays readable (not bloated)
- Headers for filtering/metadata
- Payload for business data
- Consumer filters match subjects. Inspect message headers in application code when routing on metadata.

---

## JetStream Configuration Checklist

When designing JetStream subjects:

- [ ] **Stream Subjects Defined**: Clear subject filters for each stream?
- [ ] **Consumer Filters**: Each consumer has appropriate filter_subject?
- [ ] **Retention Policy**: max_age set appropriately per domain?
- [ ] **Storage Strategy**: File vs memory decided per workload?
- [ ] Which updates must apply in order, and what enforces that order during redelivery?
- [ ] **Ordering Semantics**: Aggregate ID in subject for ordered consumers?
- [ ] **Headers Used**: Metadata is in headers or payload instead of an unbounded subject?
- [ ] **Mirroring**: Cross-region streams planned?
- [ ] **Scaling Plan**: Stream boundaries follow retention, ownership, and consumer topology?
- [ ] **Consumer Semantics**: Pull or push, ack policy, redelivery, backoff, and max pending are explicit?
- [ ] **Backpressure**: Pull limits or flow control are configured for slow consumers?
- [ ] **Monitoring**: Subjects planned for stream/consumer metrics?

---

## Migration: Core NATS → JetStream

**Scenario**: Existing pub/sub, now want persistence.

**Step 1: Existing Core NATS**:
```nats
Publisher: orders.created.us-west.order-123
Subscriber: orders.created.>
```

**Step 2: Add JetStream (Dual System)**:
```nats
# Keep existing subjects (unchanged)
Publisher: orders.created.us-west.order-123
Subscriber 1 (Core): orders.created.>      (memory only)
Subscriber 2 (JS): orders.created.>        (persisted)
```

**Step 3: Switch to JetStream**:
```nats
# Publishers unchanged
Publisher: orders.created.us-west.order-123

# Subscribers migrate to JetStream
Consumer: filter_subject: "orders.created.>"
```

**No subject changes needed** if your subjects are well-designed!
