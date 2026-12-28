# Aggregate Boundary Design Patterns

## Contents
- Aggregate boundary examples
- Testing a proposed split

---

## Aggregate Boundary Design Patterns

### Pattern 1: Single Entity (Most Common)

 CORRECT: One aggregate per entity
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
Consistency: Only one order being modified at a time
```

---

### Pattern 2: Composite Entity (Proper Composition)

 CORRECT: Aggregate contains related child entities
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
    method: credit_card, amount: $400

Events in stream:
  1. OrderCreated (customer-789, 3 items)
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

### Pattern 3: Collection (ANTI-PATTERN - DO NOT USE)

 WRONG: Treating a collection as aggregate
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

Solution: Use a projection/read model query instead, not an aggregate
  - Query: "GetAllOrdersByCustomer(customer-id)"
  - Query: "GetOrdersByStatus(status)"
  - Rebuild from individual Order streams on-demand
```

---

### Pattern 4: Event Log (ANTI-PATTERN - DO NOT USE)

 WRONG: Using aggregate as event log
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

Solution: Use separate event logs or time-series database
  - Keep dedicated event streams: Order, Payment, Inventory, User
  - Use time-series DB for metrics/logs: Prometheus, DataDog, ELK
  - Query system logs separately from domain events
```

---

### Pattern 5: Historical Aggregate (GOOD - When Needed)

 CORRECT: Keep historical data for audit/compliance
```
Aggregate: ArchivedOrder
Root Identity: archivedOrderId (e.g., 'archived-order-001')
Purpose: Regulatory compliance (7-year retention)

Contains: Snapshot + audit trail of an order
Events:
    1. OrderArchived (original order-123 on 2023-12-31)
       - reason: compliance_retention
       - originalData: { id, customerId, items, total, dates }

    2. AuditLogAdded (accessed by accounting, 2024-01-15)
       - accessor: accounting@company.com
       - action: viewed for tax audit

    3. AuditLogAdded (accessed by auditor, 2024-02-01)
       - accessor: auditor@firm.com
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

## Testing a proposed split

Use a pair of concurrent commands to test a proposed change in stream identity.

- **Across entities.** Separate orders can usually advance independently. Check for shared constraints such as a customer credit limit. Identify which decision reserves credit before either order is accepted.
- **Within an entity.** Moving order lines into separate streams could let two changes each pass a limit on the order total. Preserve the order-wide decision even if line details live elsewhere.
- **Across time.** An annual boundary works only if earlier obligations have expired or carry forward explicitly. Try a late correction, retry or cancellation from the prior period.

Distinguish the cost of reconstructing state from the cost of coordinating a decision. A long stream of meaningful facts can represent one valid boundary. A short stream containing unrelated entities can still serialize independent writers.

If events lack business meaning, review their purpose before changing the key. Keep facts required for audit and replay. If a query needs only a summary, consider a projection. Before archiving inactive history, verify that recovery can still reconstruct every outstanding obligation.
