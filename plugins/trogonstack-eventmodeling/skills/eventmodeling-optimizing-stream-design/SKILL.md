---
name: eventmodeling-optimizing-stream-design
description: "Design event streams with proper stream identity to keep streams appropriately sized, avoid unnecessary snapshotting, and balance performance with simplicity. Use when concerned about stream length, planning performance, or validating stream design before implementation. Do not use for: designing the initial event model structure (use eventmodeling-designing-event-models) or general architectural validation (use eventmodeling-validating-event-models)."
allowed-tools:
  - AskUserQuestion
  - Write
---

# Optimizing Stream Design

## Interview Phase (Optional)

**When to Interview**: Skip if the user has specified: expected event frequency, stream lifetime, and growth patterns. Interview when stream length concerns exist but growth estimates are unclear.

**Interview Strategy**: Establish growth expectations and performance requirements before recommending snapshotting. Check whether the concern is replay time, write contention or both.

### Critical Questions

1. **Growth Estimates** (Impact: Determines if snapshotting is needed or if stream design should change)
   - Question: "Estimate events: (A) Per entity per day, (B) Lifetime total, (C) Growth over years. Example: 5-10 events/order, 1-10 million orders/year?"
   - Why it matters: Lifetime volume affects replay cost. Peak writes per key affect contention.
   - Follow-up triggers: If a stream is busy, check which decisions need the same order and which could proceed independently.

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
- Project lifetime stream length from event rates over time
- Determine whether redesign or snapshotting analysis is warranted

**Phase 2: SLA Requirements** (Question 2)
- Identify read latency requirements per command
- Determine whether read models or direct stream replay satisfies the SLA
- Identify the measurements needed to choose an optimization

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
- Busiest key, rule it protects and competing operations: [where relevant]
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

## Stream Design Analysis Framework

### Design first, snapshot second

Start with the business decision. Does the stream group the facts needed to
make it, or does it also collect unrelated activity? Before adding snapshots,
check whether a narrower identity, a meaningful change in event granularity
or a projection would address the problem. Preserve facts needed for audit
and replay.

Compare replay latency with write contention at the busiest key. A short
stream can receive most writes. A snapshot can reduce replay work while
leaving those writers in contention. Before splitting a stream, show which
decisions can proceed independently and how each invariant survives the split.
If one key dominates or ownership must move, use
`trogonstack-engineering:assess-partitionability` when available.

### Estimate stream growth

Estimate events for a single key over its lifetime. For a steady rate,
multiply events per period by the number of periods. For a changing rate,
sum the projected events for each period. Growth in the number of keys
can increase total storage while individual histories stay short.

Use a separate estimate for peak writes per key. High total volume across
independent keys and high volume on one key call for different responses.

### Choose the next check

| Observation | Check | Possible action |
| --- | --- | --- |
| A long history meets the replay and recovery targets | Does it still represent one decision boundary? | Keep the stream intact if it does. |
| Replaying history delays commands | Measure load and fold time on representative histories. | Compare snapshot plus tail replay with full replay. |
| Readers repeatedly scan many streams | What freshness does the reader require? | Use a projection when its lag is acceptable. |
| Independent commands contend on one stream | Try simultaneous decisions against the proposed split. | Split only if every shared rule still has an owner. |
| One ordered key saturates its writer | What work can happen outside the ordered decision? | Move independent work off the writer and measure again. |

## Read as needed

- For an estimated workload, use the [growth examples](references/domain-patterns.md#estimating-lifetime-volume) and [decision matrix](references/domain-patterns.md#quick-decision-matrix) to choose a representative replay test.
- For competing identities, compare [aggregate patterns](references/patterns.md) and [test the proposed split](references/patterns.md#testing-a-proposed-split). For a growing stream, follow the [size decision tree](references/patterns.md#stream-size-decision-tree) and [red flags](references/patterns.md#red-flags-and-remedies).
- For slow replay, check [snapshot criteria and costs](references/snapshotting.md). If requirements are unclear, use [provisional workloads](references/snapshotting.md#when-requirements-are-unknown).
- For a snapshot implementation, compare [intervals and versions](references/snapshotting.md#snapshot-frequency-and-versioning), then verify [cleanup and recovery](references/snapshotting.md#snapshot-cleanup) against the [implementation checklist](references/domain-patterns.md#implementation-checklist).

## Quality Checklist

- [ ] Each stream is identified by a business entity identity (e.g., `orderId`), not a category or type
- [ ] No stream grows unboundedly without a design reason — event frequency and stream lifetime estimated
- [ ] Any proposed split preserves atomic decisions, ordering and retry behavior
- [ ] Each optimization addresses a specific cost and has been compared with keeping the current design
- [ ] Any snapshot proposal identifies the measured or estimated replay cost it addresses
- [ ] Command handler state is reconstructed from stream events — no persistent state stored outside the stream
- [ ] Each stream can be independently versioned and replayed without affecting other streams

