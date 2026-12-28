---
name: eventmodeling-optimizing-stream-design
description: "Design event streams with proper stream identity to keep streams appropriately sized, avoid unnecessary snapshotting, and balance performance with simplicity. Use when concerned about stream length, planning performance, or validating stream design before implementation. Do not use for: designing the initial event model structure (use eventmodeling-designing-event-models) or general architectural validation (use eventmodeling-validating-event-models)."
allowed-tools:
  - AskUserQuestion
  - Write
---

# Optimizing Stream Design

## Check the decision boundary

Identify the stable key and the rule that concurrent commands must preserve, even on one server. Compare replay latency with write contention at the busiest key. A short stream can receive most writes. A snapshot can reduce replay work while those writers still compete.

Treat the size bands, growth factors and cost estimates in this skill and its references as examples to test. When a rule of thumb conflicts with measured behavior or a business invariant, follow the evidence and preserve the invariant. A long history alone does not justify splitting it.

Read only the guidance needed for the decision.

- For workload estimates, use the [growth calculations and read paths](references/stream-boundary-checks.md#estimating-lifetime-volume). Sum the per-period estimates when rates change.
- Before changing a key, [test competing commands](references/stream-boundary-checks.md#testing-a-proposed-split). If one key dominates or ownership must move, use `trogonstack-engineering:assess-partitionability` when available.
- When replay misses its target, [compare snapshot intervals](references/snapshot-recovery.md#snapshot-frequency-and-versioning). A format change alone can keep the same logical stream. Verify [recovery before cleanup](references/snapshot-recovery.md#snapshot-cleanup).

## Interview Phase (Optional)

**When to Interview**: Skip if the user has specified: expected event frequency, stream lifetime, and growth patterns. Interview when stream length concerns exist but growth estimates are unclear.

**Interview Strategy**: Establish growth expectations and performance requirements before recommending snapshotting. Most snapshotting proposals stem from poor stream boundary design, not genuine volume — surface the estimates first to distinguish real performance concerns from design problems.

### Critical Questions

1. **Growth Estimates** (Impact: Determines if snapshotting is needed or if stream design should change)
   - Question: "Estimate events: (A) Per entity per day, (B) Lifetime total, (C) Growth over years. Example: 5-10 events/order, 1-10 million orders/year?"
   - Why it matters: Growth estimates reveal if streams will genuinely be too long or if design is wrong
   - Follow-up triggers: If estimates exceed 300 events per stream lifetime → ask "Is the stream identity correct? Could this stream be split by a narrower business entity?"

2. **Performance SLAs** (Impact: Determines acceptable latency and snapshotting decisions)
   - Question: "Performance requirements? (A) <100ms read latency, (B) <1s acceptable, (C) Eventual consistency OK?"
   - Why it matters: Strict SLAs might need snapshotting; loose SLAs often don't
   - Follow-up triggers: If (A) → ask "Which commands specifically need sub-100ms replay? Are those commands reading from a read model or replaying the stream directly?"

### Interview Flow

**Conditional Entry**:
```
If user has provided:
  - Event frequency estimate (per entity per day or per transaction)
  - AND stream lifetime estimate (months or years)
  - AND read latency SLA (or confirmation that eventual consistency is acceptable)

Then: Skip interview, proceed directly to stream analysis

Else: Conduct interview
```

**Phase 1: Growth Estimation** (Question 1)
- Establish per-entity event volume
- Project lifetime stream length using the estimation formula
- Determine whether redesign or snapshotting analysis is warranted

**Phase 2: SLA Requirements** (Question 2)
- Identify read latency requirements per command
- Determine whether read models or direct stream replay satisfies the SLA
- Compare the measured replay cost with the time available to the command

### Capturing Interview Findings

Append findings to the project's event modeling file:

**File**: `.trogonai/interviews/[project-name]/EVENTMODELING.md`

Use Write tool to add/update this section:

```markdown
## Optimizing Stream Design (eventmodeling-optimizing-stream-design)

### Growth Estimates
[From Q1: Events per entity per day, lifetime total, annual growth]

### Performance SLAs
[From Q2: Latency requirements per command or view]

### Optimization Decisions
- Streams requiring redesign: [list or "None"]
- Streams where snapshotting is justified: [list or "None"]
- Streams within acceptable bounds: [list]
```

Update Interview Trail:
```markdown
| Optimization | eventmodeling-optimizing-stream-design | Done | Stream growth estimates, SLA review, snapshotting decisions |
```

---

## Stream Design Optimization

**Purpose**: Optimize event stream design by validating stream boundaries, estimating growth, and making snapshotting decisions based on design quality—not just size.

**Applies To**: Any domain - e-commerce, banking, SaaS, marketplace, healthcare, etc.

**When to Use**:
- After defining event streams in domain analysis
- When concerned about stream length or performance
- Before implementing to validate stream design
- During performance planning to determine snapshotting strategy
- When redesigning streams for scalability

**What It Does**:
1. Analyzes event stream design for proper event organization
2. Estimates stream growth over time
3. Identifies when snapshotting is genuinely needed vs. design issue
4. Recommends optimal stream identity boundaries
5. Balances performance optimization against complexity
6. Provides snapshotting strategy without over-engineering

---

## Core Principle: Design First, Snapshot Second

**Golden Rule**:
> If you find yourself needing to snapshot because the stream is too long, first ask: "Is my stream identity wrong?" Usually, the answer is yes.

Snapshotting is a **performance optimization**, not a design problem. Good stream design (proper identity boundaries) often eliminates the need for snapshotting entirely.

---

## Stream Design Analysis Framework

### 1. Estimate Stream Growth

**Formula**:
```
Estimated Stream Length (total events/instance) =
Events Per Aggregate Instance Per Year (events/instance/year)
  × Lifetime of Instance (years)
  × Annual Growth Factor (dimensionless year-over-year multiplier ≥ 1.0)
```

**Quick Examples**:

**E-commerce Order**: 8 events/year × 1.5 year lifetime = 8-16 events → NOT NEEDED

**Banking Account**: 100-200 events/year × 10 years = 1000-2000 events → CONSIDER AT 1000+

**Order Processing**: 100+ events/year × 5 years = 300-500+ events → PROBABLY NEEDED

**SaaS User**: 12-60 events/year × 5 years = 60-300 events → RARELY NEEDED

### 2. Identify Stream Length Categories

Use the ranges to choose what to measure. A 40-event stream can have competing writers, and a 5,000-event stream can meet every target. Keep a sound boundary when latency, throughput and recovery meet requirements. If evidence is missing, name the next measurement.

| Length | Status | Action | Snapshotting |
|--------|--------|--------|--------------|
| < 50 events | Short | Check for contention | Check replay if commands are slow |
| 50-99 events | Short | Monitor growth | Establish baseline replay time |
| 100-299 events | Growing | Review boundary | Compare if replay delays commands |
| 300-999 events | Long | Check for unrelated decisions | Measure replay at peak demand |
| 1000+ events | Long | Test recovery and write contention | Compare full replay with snapshot plus tail |

---

## Quick Decision Matrix

| Stream Length | Read Pattern | Frequency | Action |
|---|---|---|---|
| < 50 | Any | Any | Check slow operations even on short histories |
| 50-99 | Any | Any | Monitor replay time |
| 100-299 | From Model | Any | Check projection freshness |
| 100-299 | Stream Replay | Low | Check cold replay time |
| 100-299 | Stream Replay | High | Measure cumulative replay time at peak demand |
| 300-999 | From Model | Any | Check rebuild time |
| 300-999 | Stream Replay | Any | Separate replay cost from waiting on writers |
| 1000+ | Any | Any | Test the longest history against recovery and latency targets |

---

## Reference Files

**Aggregate Boundary Design**: See [patterns.md](references/patterns.md) for:
- 5 aggregate patterns (single entity, composite, collections, event logs, historical)
- Stream size decision tree
- Red flags that warrant investigation
- Tips for optimal stream design

**Snapshotting Strategy**: See [snapshotting.md](references/snapshotting.md) for:
- Criteria for when snapshotting is truly needed
- Context-based decision thresholds
- Snapshot frequency, versioning, and cleanup strategies
- Cost-benefit analysis

**Domain-Specific Guidance**: See [domain-patterns.md](references/domain-patterns.md) for:
- E-commerce patterns (orders, carts, accounts)
- Banking patterns (accounts, transactions, loans)
- SaaS patterns (subscriptions, workspaces, data collections)
- Implementation checklist

---

## Key Insights

### Why Snapshotting Usually Isn't the Answer

```
Before implementing snapshotting, ask:

1. Are unrelated decisions competing for the same revision?
   → YES: Test whether a split removes contention while preserving every shared rule.

2. Can I reduce event granularity?
   → YES: Batch events or create coarser state changes.

3. Am I using a read model for this aggregate?
   → NO: Create a read model (cached projection).
      Check rebuild time and command replay separately.

4. Have I measured actual replay latency?
   → NO: Measure first. Most systems exceed expectations.

Compare only alternatives that preserve the required decisions.
Consider snapshots when replay is the measured bottleneck.
```

### The Snapshotting Trade-off

```
Snapshotting Complexity ≈ 2-3x Complexity of Better Design

Before snapshot:  50 lines of code, simple, testable
With snapshots:   150+ lines, versioning, recovery logic, testing matrix

Compare the cost of a split with snapshot maintenance even below 300 events.
```

---

## Quality Checklist

- [ ] Each stream is identified by a business entity identity (e.g., `orderId`), not a category or type
- [ ] No stream grows unboundedly without a design reason — event frequency and stream lifetime estimated
- [ ] Any proposed split preserves atomic decisions, ordering and retry behavior
- [ ] Each optimization addresses a specific cost and has been compared with keeping the current design
- [ ] Any snapshot proposal identifies the measured or estimated replay cost it addresses
- [ ] The same evidence standard applies below and above 1000 events
- [ ] If snapshotting is proposed, all simpler alternatives (split stream, shorter lifetime) have been eliminated first
- [ ] Command handler state is reconstructed from stream events — no persistent state stored outside the stream
- [ ] Each stream can be independently versioned and replayed without affecting other streams

