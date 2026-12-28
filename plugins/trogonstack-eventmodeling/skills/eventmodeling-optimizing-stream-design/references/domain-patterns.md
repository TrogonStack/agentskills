# Domain-Specific Stream Size Patterns

## Contents
- [Estimating lifetime volume](#estimating-lifetime-volume)
- [Quick decision matrix](#quick-decision-matrix)
- E-commerce patterns
- Banking patterns
- SaaS patterns
- Implementation checklist

---

## Estimating lifetime volume

Use one business identity as the unit. The examples below illustrate how to choose test histories. Substitute observed rates, lifetimes and event sizes when available.

| Example history | Events per year for one key | Lifetime | Estimated events |
| --- | ---: | ---: | ---: |
| E-commerce order | 8 | 1.5 years | 12 |
| Bank account | 100 to 200 | 10 years | 1,000 to 2,000 |
| Long-running order process | At least 100 | 5 years | At least 500 |
| SaaS user | 12 to 60 | 5 years | 60 to 300 |

For steady activity, multiply the rate by the lifetime. For annual growth, sum each year's rate. A key starting at 100 events per year with 20% annual growth accumulates `100 + 120 + 144 = 364` events in three years. If only the number of new users grows, the existing user's replay cost can stay flat.

## Quick decision matrix

Use the ranges to select a check. Test the actual read path, including the busiest key. A slow 40-event replay deserves investigation even when a 5,000-event replay meets its target.

| Events per key | Read path and frequency | Next check |
| --- | --- | --- |
| Under 50 | Any | Keep a baseline for replay time and event size. Investigate observed delays. |
| 50 to 99 | Any | Compare normal growth with bursts on one key. |
| 100 to 299 | Projection | Check freshness and rebuild time. A command may still replay events. |
| 100 to 299 | Occasional full replay | Check cold reads against the latency target. |
| 100 to 299 | Frequent full replay | Measure cumulative work and peak latency under concurrency. |
| 300 to 999 | Projection | Time a rebuild and check whether the same stream serves independent decisions. |
| 300 to 999 | Full replay | Review identity and event granularity. Compare a snapshot plus later events with full replay. |
| 1,000 or more | Any | Test recovery at the longest expected history. Distinguish an expensive replay from conflicting writes before choosing a remedy. |

For example, loading 200 events once a minute costs 200 event applications per minute. At 20 loads per second the same history costs 240,000 applications per minute. Measure that work separately from update contention. A projection can avoid repeated query replays while the write path still enforces the same rule.

## E-commerce Domain

**Order Aggregate**:
```
Events: 5-20
Lifetime: 1-3 years
Frequency: 1 event per few days
Stream Length: 8-60 events
Snapshotting: NOT NEEDED 
Reason: Short entity lifetime, low frequency, few state changes
```

**Shopping Cart Aggregate**:
```
Events: 5-50+ (add/remove items many times)
Lifetime: 30 minutes to 2 years (varies widely)
Frequency: 1-10 events per hour (if active)
Stream Length: 10-500+ events (depends on user behavior)
Snapshotting: RARELY (only for frequent shoppers) 
Strategy: Separate active and abandoned carts when abandonment ends the lifecycle.
Check whether a returning customer can resume an abandoned cart before separating histories.
```

**User Account Aggregate**:
```
Events: 2-10 per year (profile updates, settings changes)
Lifetime: 5-10+ years
Frequency: Very low (events measured in months apart)
Stream Length: 10-100 events
Snapshotting: NOT NEEDED 
Reason: Infrequent events, long lifetime, many separate streams
```

---

## Banking Domain

**Account Aggregate**:
```
Events: 50-500+ per year (deposits, withdrawals, fees)
Lifetime: 10-50+ years
Frequency: 0.1-2 events per day
Stream Length: 500-25,000+ events
Example: Compare full replay and snapshot recovery at 5,000 events.
Consider periods or account types only if each can enforce its own rules.
Check how balances and pending holds carry across a period boundary.
For regulatory access, test reconstructing a past balance from retained evidence.
```

**Transaction Aggregate**:
```
Events: 1-5 (Requested → Processing → Settled)
Lifetime: 1-2 months (then archived)
Frequency: Single transaction, short lifecycle
Stream Length: 2-5 events
Snapshotting: NEVER NEEDED 
Reason: Tiny, immutable after completion
```

**Loan Aggregate**:
```
Events: 100-500+ (payments, rate changes, modifications)
Lifetime: 5-30 years
Frequency: 1-5 events per month
Stream Length: 1000-10,000+ events
Example: At 5,000 events, measure replay for a payment against an active loan.
Compare grouping by loan product, payment period or status.
ActiveLoan and CompletedLoan can be separate views of the same history.
Check whether a payment correction can reopen a completed loan.
Preserve loan identity and outstanding obligations across periods.
```

---

## SaaS Domain

**Subscription Aggregate**:
```
Events: 2-20 (Created, Upgraded, Downgraded, Cancelled)
Lifetime: 1-5+ years
Frequency: 1-5 events per year
Stream Length: 5-100 events
Snapshotting: NOT NEEDED 
Reason: Low frequency, well-defined lifecycle
```

**User Workspace Aggregate**:
```
Events: 10-100+ (members added, roles changed, settings updated)
Lifetime: 2-5+ years
Frequency: 0.5-5 events per month
Stream Length: 10-500 events
Snapshotting: NOT NEEDED 
Reason: Moderate frequency, small discrete events
```

**Data Collection Aggregate**:
```
Events: 100-10,000+ (data points added, processed, analyzed)
Lifetime: 1-5+ years
Frequency: 1-1000+ events per day (varies wildly)
Stream Length: 100-50,000+ events
Compare boundaries by data type, time period or processing stage.
Do the events describe independent entities or one evolving decision?
Check which data points can be accepted independently and which share a limit.
For a single long-lived entity, test a snapshot if replay is slow.
Keep combined queries separate from decisions that need a common order.
```

---

## Implementation Checklist

Before implementing snapshotting, answer ALL of these:

```
Design Questions:
[ ] Does this aggregate have a single business identity?
[ ] Would a split preserve each rule under competing writes?
[ ] Are there natural lifecycle phases (archived vs. active)?
[ ] Is event granularity appropriate (not too fine)?

Performance Questions:
[ ] Have I measured replay latency?
[ ] Does latency exceed acceptable threshold?
[ ] Does replay account for the delay a snapshot would address?
[ ] Or is it a design problem?

Cost-Benefit Questions:
[ ] How many writes per second?
[ ] How many reads per second?
[ ] What's the read latency requirement (SLA)?
[ ] Is snapshotting complexity worth the benefit?

Operational Questions:
[ ] How will I version snapshots?
[ ] How will I test snapshot recovery?
[ ] How will I monitor snapshot health?
[ ] Can I implement this given current skills?
```

Compare feasible choices against the same workload and required guarantees. If a simpler design solves the measured problem, prefer it. If replay still misses the target and the boundary must stay intact, test the snapshot design and its recovery path before rollout.
