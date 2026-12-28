# Aggregate Boundary Design Patterns

- [Aggregate boundary examples](#aggregate-boundary-examples)
- [Stream size decision tree](#stream-size-decision-tree)
- [Red flags and remedies](#red-flags-and-remedies)
- [Testing a proposed split](#testing-a-proposed-split)
- [Stream design tips](#stream-design-tips)

---

## Aggregate boundary examples

An aggregate groups the facts needed to enforce a business rule. Several aggregates may share a physical log. Choose the identity for a decision before choosing how to store its history.

### Single entity

Each order can progress independently when its own history determines which changes are allowed.
```
Aggregate: Order
Root Identity: orderId (e.g., 'order-123')
Entity: The specific order
Lifetime: 1-2 years

Events in stream:
  1. OrderCreated (2024-01-15)
  2. OrderLineAdded (2024-01-15)
  3. OrderLineAdded (2024-01-15)
  4. OrderConfirmed (2024-01-16)
  5. PaymentProcessed (2024-01-16)
  6. OrderShipped (2024-01-20)
  7. OrderDelivered (2024-01-25)

Stream Length: 7 events
Snapshotting: NOT NEEDED 

Identity Principle: orderId is the natural business key
Boundary: Everything about THIS specific order, nothing else
Consistency: Competing changes to this order must check its current revision
```

---

### Composite entity

An order and its lines share a boundary when confirmation depends on the total of all lines.
```
Aggregate: Order
Root Identity: orderId (e.g., 'order-456')

Contains related children (same lifetime):
  - OrderLines: 3 items
    * Line 1: productId=prod-A, qty=2, price=$50
    * Line 2: productId=prod-B, qty=1, price=$100
    * Line 3: productId=prod-C, qty=5, price=$10

  - ShippingAddress:
    street: 123 Main St, City: Portland, State: OR

  - PaymentInfo:
    method: credit_card, amount: $250

Events in stream:
  1. OrderCreated (customer-789)
  2. OrderLineAdded (item 1)
  3. OrderLineAdded (item 2)
  4. OrderLineAdded (item 3)
  5. OrderConfirmed (payment method selected)
  6. PaymentProcessed (authorization complete)
  7. OrderShipped (tracking 123456)

Stream Length: 7 events
Snapshotting: No replay bottleneck in this example

Pattern: Small, bounded number of children per parent
Lifetime: Parent and all children created/destroyed together
Consistency: All modified as a unit (can't ship without payment, etc.)
```

---

### Collection of unrelated entities

Treating every order as part of one aggregate makes unrelated writes compete.
```
Bad Aggregate: AllOrders
Root Identity: "all-orders-collection" (artificial, meaningless)

Contains: Every order ever created
Events:
    1. OrderCreated (customer-001, order-001)
    2. OrderCreated (customer-002, order-002)
    3. OrderCreated (customer-001, order-003)
    4. OrderCreated (customer-003, order-004)
    ... (continues forever, unbounded)

Month 1: 50,000 events
Year 1: 600,000 events
Year 5: 3,000,000 events 

Stream Length: 1,000,000+ events
The collection is useful for queries. Making it the consistency
boundary forces unrelated orders to compete for the same revision.
A snapshot can reduce replay time while leaving that contention intact.
Before separating order decisions, check for shared limits.

Build a projection from the individual order histories for these queries.
  - Query: "GetAllOrdersByCustomer(customer-id)"
  - Query: "GetOrdersByStatus(status)"
  - Rebuild from individual Order streams on-demand
```

---

### Shared event log

The log can serve many readers even when no business rule depends on its entire history.
```
Bad Aggregate: SystemLog
Root Identity: "system-log" (meaningless placeholder)

Contains: Every system event imaginable
Events:
    1. UserLoggedIn (user-123)
    2. OrderCreated (order-456)
    3. PaymentProcessed (payment-789)
    4. InventoryUpdated (sku-101)
    5. UserLoggedOut (user-123)
    6. UserLoggedIn (user-223)
    ... (grows indefinitely, no pattern)

Per Day: 100,000+ events
Per Year: 36,500,000+ events 

Stream Length: 10,000,000+ events
A shared log can store independent business histories. Using its global
position as the expected revision for every command would make unrelated
writes conflict. Check concurrency against the relevant logical history.

Give each use its own view of the log.
  - Replay only the relevant Order, Payment, Inventory or User history.
  - Send metrics to a time-series store.
  - Query operational logs separately from domain events.
```

---

### Historical aggregate

The archive preserves the closed order while its access history continues to grow.
```
Aggregate: ArchivedOrder
Root Identity: archivedOrderId (e.g., 'archived-order-001')
Purpose: Regulatory compliance (7-year retention)

Contains: Snapshot + audit trail of an order
Events:
    1. OrderArchived (original order-789 on 2023-12-31)
       - reason: compliance_retention
       - originalData: { id, customerId, items, total, dates }

    2. AuditLogAdded (accessed by accounting, 2024-01-15)
       - accessor: accounting-team
       - action: viewed for tax audit

    3. AuditLogAdded (accessed by auditor, 2024-02-01)
       - accessor: external-auditor
       - action: reviewed for compliance

  ... (additional audit entries over time)

Lifetime: 7 years (regulatory requirement)
Stream Length: 500-2000 events (audit entries added slowly)
Snapshotting: Not needed (historical, not active) 

Key architectural principles:
  - Completely separate from active Order aggregate
  - Active Order is for current business operations
  - Archived Order is immutable historical record
  - Different access patterns, different SLAs
```

---

## Stream size decision tree

Start with the decision that loads this history. If the stream exists only to answer a query, examine the projection or index first. If a command needs the history, identify the key and the rule it protects. Count events for that key, even when storage combines many keys.

Use these example bands to choose an investigation. Measured performance and business rules take precedence at every size.

| Events per key | Question | Next step |
| --- | --- | --- |
| Under 100 | Are replay time and write contention within target? | If so, keep the design. If writes queue up, check whether unrelated commands use the same revision. |
| 100 to 999 | Does each event record a meaningful change? | If growth reflects real activity, monitor the busiest key. If implementation details dominate, review event granularity. |
| 1,000 to 4,999 | Could profile edits and session activity proceed independently? | Test a split. If the rule requires one history, measure how often it is replayed and how much of the command budget it consumes. |
| 5,000 to 10,000 | Which operation pays the replay cost? | Try a projection for repeated queries. For a slow command with a sound boundary, compare full replay with a snapshot at revision 5,000 plus subsequent events. |
| Over 10,000 | Does one key still represent a single decision boundary? | Separate unrelated lifecycles where safe. For one coherent history, time recovery at projected volume and keep the boundary if it meets the target. |

For example, suppose a worker receives 12 commands per second and replays the same history for each. A 40 ms replay leaves 60 ms of a 100 ms command budget. On a serial worker, those replays occupy 480 ms of every second. Measure end-to-end latency under load before deciding whether replay is the bottleneck.

## Red flags and remedies

| Signal | What to investigate | Possible remedy |
| --- | --- | --- |
| One key gains over 1,000 events per day | Does the rule require every `UserClickedButton` or only `UserCompletedTask`? | Capture completion as a business fact. Batch telemetry separately if individual clicks have no bearing on decisions or audit. |
| Thousands of records have no business meaning | Is `SystemMetricRecorded` needed by a command? | Send measurements to a time-series store and query them there. |
| Unrelated entities compete for one revision | Do changes to different orders conflict in `AllOrders`? | Use an `Order` history per order ID and project customer views. Assign any shared credit decision explicitly. |
| A snapshot approaches 80% of history size | For a 1,000 KiB history, compare loading an 800 KiB snapshot plus a 100 KiB tail with full replay. | The candidate saves only 100 KiB of reads. Measure decoding and state reconstruction too. Remove derived data from the snapshot if it is cheap to rebuild. |
| Nobody can name a decision for the stream | Is `SystemEvents` used only to answer reporting questions? | Build a projection over the relevant histories and keep the shared log for consumers that need it. |
| Stream length doubles every six months | Are more entities sharing a key, or is a single entity busier? | Consider separate annual groups such as `2024-Orders` and `2025-Orders` for storage. Check late changes before introducing a time boundary into the model. |

## Testing a proposed split

Use a pair of concurrent commands to test a proposed change in stream identity.

- **Across entities.** Separate orders can usually advance independently. Check for shared constraints such as a customer credit limit. Identify which decision reserves credit before either order is accepted.
- **Within an entity.** Moving order lines into separate streams could let two changes each pass a limit on the order total. Preserve the order-wide decision even if line details live elsewhere.
- **Across time.** An annual boundary works only if earlier obligations have expired or carry forward explicitly. Try a late correction, retry or cancellation from the prior period.

Distinguish the cost of reconstructing state from the cost of coordinating a decision. A long stream of meaningful facts can represent one valid boundary. A short stream containing unrelated entities can still serialize independent writers.

If events lack business meaning, review their purpose before changing the key. Keep facts required for audit and replay. If a query needs only a summary, consider a projection. Before archiving inactive history, verify that recovery can still reconstruct every outstanding obligation.

## Stream design tips

- **Compare redesign and snapshot costs.** Splitting a stream can remove unnecessary contention. Price the migration, new coordination and recovery work against maintaining snapshot formats and testing restores.
- **Choose meaningful event granularity.** A single `UserUpdatedProfile` can represent a single edit. Preserve `FirstNameChanged` and `LastNameChanged` separately when either change has independent approval, audit or downstream consequences.
- **Split by independent decisions.** Consider `UserProfile`, `UserPreferences` and `UserSessions` within a large `UserAccount`. Check that disabling the account still prevents new sessions. Apply the same test before separating `OrderLine` from `Order`.
- **Archive completed work.** When moving an `ActiveSubscription` to an `ArchivedSubscription` after cancellation, retain the subscription ID and test a late refund or reactivation. Verify that the archive can be restored within the recovery target.
- **Measure before optimizing.** Replay the same histories with and without the proposed change. Compare results, tail latency, conflicts and recovery time at the same concurrency. Reject any improvement that changes a required decision.
