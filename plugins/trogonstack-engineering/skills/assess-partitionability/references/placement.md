# Choosing placement

Separate the key that identifies related work from the rule that locates it. Adding capacity should leave business identifiers, request identities and ordering scopes intact.

## Test the workload

Compare candidate keys using the busiest interval as well as normal traffic. Estimate requests, bytes and processing time per key. Count how often a decision would need another owner, how many owners a common read touches and how much data a move or restore would copy. Label estimates and name the measurement that would change the choice.

If one key alone exceeds an owner's capacity, distributing other keys cannot fix it. Separate independent work such as indexing or serving stale-tolerant reads. Split writes only if the rule permits independent decisions, for example by allocating disjoint portions of a finite budget. Otherwise preserve serialization and bound the backlog.

## Choose a mapping

| Constraint | Candidate | Check before choosing |
| --- | --- | --- |
| Related ranges are read together | Map ordered ranges to owners | A growing tail can concentrate writes. Can a busy range split without breaking a decision? |
| A fixed set of logical partitions should move in groups | Hash the key into stable slots and map slots to owners | Slot count sets the granularity of future moves. Keep it independent of the live owner count. |
| Members change frequently and lookups must be cheap | Place virtual nodes on a consistent hash ring and select the next eligible node clockwise | Token distribution affects balance. Compare the keys that move on a join or departure. |
| A modest set of eligible owners changes independently | Score each key against each owner with rendezvous hashing and take the highest score | A lookup scores every candidate. Weighting must reflect capacity. |
| Residency, exceptions or deliberate moves control placement | Use explicit, versioned assignments | Decide who publishes changes and how stale readers refresh them. |

Restrict candidates to eligible locations before balancing. Explain what changes in the current mapping. For example, a key with hash value 7 maps to owner 1 with `7 % 3` and owner 3 with `7 % 4`. Even a key with hash value 6 changes from owner 0 to owner 2, though both owners remain available.

For existing state, distinguish a proposed target from the owner currently allowed to accept writes. Describe how data reaches the target and when routing can safely switch. A new mapping alone moves no data.

## Compare two layouts

Keep the same representative input and add or remove an owner. Compare the fraction of keys moved, bytes moved, peak load per owner and cross-owner decisions. A small fraction of keys can still carry most of the work.

Where several implementations compute a route, agree on canonical key bytes, hash algorithm, membership version and tie breaking. Use shared input and output examples. Treat a change to these rules as a possible data migration.
