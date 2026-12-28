---
name: assess-partitionability
description: Assess which data and operations can grow or move independently. Use when choosing identity, ordering or ownership boundaries in a domain model, reviewing a partition key, or evaluating sharding, consistent hashing or rebalancing.
---

# Assess partitionability

Take one operation that changes state. Imagine two independent owners handling it at the same time. What could each accept locally that would be wrong when combined?

## Find the boundary

Use the rules and examples already available, even for a single deployment.

1. **Name the guarantee.** State what must be true when the caller hears success. Identify which changes must commit together, which need a common order and which readers can catch up later.
1. **Find the owner.** Identify the smallest scope with enough information and authority to enforce that rule. Name its stable key, including any scope needed for uniqueness. Check that each writer can obtain it before deciding. Keep machine names and physical placement out of business identity.
1. **Try to break the boundary.** Find two different keys that compete for the same resource, or one operation that touches both. If independent decisions can violate the rule, keep the decision together or explain the coordination it needs. A read that combines many keys can use a separate view if its freshness permits.

For example, two applicants can each have a valid request for the last seat. Grouping by applicant lets both succeed. The capacity decision belongs to the session. A separate rule limiting each applicant to one session per day would still span sessions.

## Decide how far to go

Give the proposed boundary, the guarantee it protects and the counterexample that tested it. If a single owner meets the requirements and no move is planned, stop there. Name a concrete reason to revisit the decision, such as contention concentrated on one key or a requirement to restore owners independently. Leave unsupported assumptions explicit.

Read only the reference that affects the decision.

- [Choosing placement](references/placement.md) when capacity, locality, skew or a change in membership warrants distributing work. Compare fixed partitions, consistent hashing and explicit assignments.
- [Moving and recovering state](references/ownership.md) when writes, retries or recovery can overlap a change of owner. Test the handoff against the original guarantee.
