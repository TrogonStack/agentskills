# Snapshotting Strategy

## When to consider a snapshot

Preserve the decision boundary while comparing replay strategies. A snapshot can shorten replay of one key's history. It cannot remove the need to serialize conflicting decisions.

1. Identify the slow operation and its latency or recovery target. A query served by a projection may never replay the full history, while a rebuild still does.
1. Measure the busiest key and a typical key under representative concurrency. Include time to read, decode and apply events. Separate waiting for a writer from rebuilding its state.
1. Compare full replay with loading a snapshot and replaying subsequent events. Check that both produce the same decisions, including after an incompatible or missing snapshot.
1. Account for snapshot writes, versioning and cleanup. If the improvement does not justify the cost, keep full replay.

If measurements are unavailable, describe a representative workload and the observation that would change the recommendation. Event count alone cannot establish a latency limit.

---

## Snapshotting Downsides to Consider

```
Complexity Cost:
  - Extra code path (snapshot loading logic)
  - Testing complexity (snapshot + delta replay)
  - Snapshot versioning challenges
  - Potential for bugs in snapshot recovery

Operational Cost:
  - Storage overhead (original events + snapshots)
  - Cleanup and archival strategies
  - Debugging difficulty (was it the snapshot?)
  - Migration burden if snapshot format changes

Performance Cost:
  - Snapshot creation cost
  - Storage I/O for snapshots
  - Memory usage during snapshot loading
  - Synchronization between events and snapshots
```

## Snapshot frequency and versioning

Measure the time to load a snapshot and replay the remaining events at peak demand. Choose an interval that meets the recovery target without excessive write cost. Retest with the busiest key and after ownership changes.

Record the logical stream identity, last included revision and snapshot format version. Reject a snapshot from a different history even if its physical position matches. Rebuild incompatible snapshots from retained history when possible. Changing the snapshot representation alone need not change the domain identity.

## Snapshot cleanup

Distinguish a disposable cache from a checkpoint required for recovery. If the complete event history is available, test rebuilding without the snapshot. If a retention policy removes history, verify the retained checkpoint and remaining events can recover the promised state before deleting the only usable copy. Include archived data and its retrieval time in recovery tests.
