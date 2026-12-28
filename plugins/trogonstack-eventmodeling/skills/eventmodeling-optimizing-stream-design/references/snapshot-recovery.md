# Testing snapshot intervals and recovery

- [When to consider a snapshot](#when-to-consider-a-snapshot)
- [Context-based thresholds](#context-based-thresholds)
- [When requirements are unknown](#when-requirements-are-unknown)
- [Snapshotting costs](#snapshotting-costs)
- [Snapshot frequency and versioning](#snapshot-frequency-and-versioning)
- [Snapshot cleanup](#snapshot-cleanup)

## When to consider a snapshot

A snapshot captures the state of one logical history through a known revision. Loading it and replaying later events can shorten recovery. The same conflicting decisions still need to be serialized.

1. Identify the slow operation and its latency or recovery target. A query served by a projection may never replay the full history, while a rebuild still does.
1. Measure the busiest key and a typical key under representative concurrency. Include time to read, decode and apply events. Separate waiting for a writer from rebuilding its state.
1. Check the stream boundary. Separate unrelated decisions if they can proceed independently. Keep a long history together when a split would weaken a business rule.
1. Compare full replay with loading a snapshot and replaying subsequent events. Check that both produce the same decisions, including after an incompatible or missing snapshot.
1. Account for snapshot writes, versioning and cleanup. If the improvement does not justify the cost, keep full replay.

For example, suppose replaying 2,000 events takes 120 ms. With a 200 ms replay budget and occasional reads, monitor growth. With a 50 ms budget, compare snapshot intervals. If the delay comes from a stale projection or waiting for another writer, investigate that path first.

## Context-based thresholds

Use these event counts as starting points for a benchmark. Event size, decoding cost, storage latency and concurrency determine whether a history meets its target.

| Access pattern | Trial history | What to measure |
| --- | --- | --- |
| Rebuild state for every command | 50 and 100 events | Repeated replay cost per key under concurrent requests |
| Read a projection or cache | Typical and largest histories | Cache misses, projection lag and rebuild time separately from ordinary reads |
| Interactive response under 50 ms | 50 events | Time left for replay after network, validation and persistence costs |
| Web response in 100 to 500 ms | 100 to 300 events | End-to-end latency at peak demand |
| Background operation with seconds or minutes available | 1,000 or more events | Completion time across the full batch and the recovery deadline |

### How often is the same history read?

For a baseline of 100 events at 1 to 10 reads per second, vary history length and request rate independently.

- Above 100 reads per second, include a shorter history such as 20 events (one fifth of the baseline). Compare it with 100 events at the same rate to isolate replay work from queueing.
- Below one read per minute, try 200 and 300 events (two and three times the baseline). Include a cold read after eviction. A rare request can still have a strict deadline.

Keep the measured workload in the comparison even when it falls outside these examples.

## When requirements are unknown

Use the model to identify who waits, what happens if the operation is late and how much work must be restored after a failure. Look for existing timeouts, recovery objectives and observed history lengths. Record any assumptions that could change the decision.

For a checkout, start by timing a 100-event cart. For a transfer awaiting confirmation, include a 50-event account and a busy account. For overnight analytics, include a 1,000-event history and measure the whole job. Replace these trial sizes with observed distributions when available. If no target exists, report the timing and the condition that would justify another experiment.

## Snapshotting costs

| Cost | Include in the comparison |
| --- | --- |
| Complexity | Additional loading path, replay from a snapshot, compatibility tests and fallback after corruption |
| Operations | Storage for retained snapshots and events, archive access, migration, cleanup and diagnostics that identify the snapshot used |
| Performance | Serialization, write I/O, loading memory, synchronization with the committed revision and replay during bursts |

Estimate storage from snapshot size and the number retained per key. Estimate write traffic from creation frequency. Discarding older snapshots reduces storage while leaving creation costs in place.

For example, a 50-line replay path might grow to 150 lines with a second loader, format conversion and fallback. That illustrates the extra paths to test. Estimate maintenance from the versions and recovery cases your system supports. Compare that effort with the cost of migrating history and coordinating writes if you split the stream.

## Snapshot frequency and versioning

### Estimate a trial interval

For an estimated lifetime of `E` events, try an interval of `N ≈ √E` events. This heuristic balances the approximate number of snapshots written (`E / N`) with the maximum tail to replay (about `N` events). It gives both counts equal weight and ignores actual I/O costs and read frequency.

| Lifetime events | Trial interval | Snapshots written | Events after the latest snapshot at the end |
| --- | --- | --- | --- |
| 10,000 | 100 | 100 | 0 |
| 100,000 | 316 | 316 | 144 |

These counts assume a completed snapshot at each multiple of the interval. An asynchronous or failed snapshot can leave a longer tail. Compare the busiest key and a typical key, including recovery after ownership changes.

### Size the interval from the replay budget

In the 2,000-event example, 120 ms of replay averages 0.06 ms per event. Suppose a snapshot loads in 10 ms and the budget is 50 ms. With roughly linear replay cost, a trial interval of 600 events gives an estimated 10 + 600 × 0.06 = 46 ms. Test the estimate just before the next snapshot under peak load. Measure write overhead and adjust the interval if either budget is missed.

### Version and validate the snapshot

Record the logical stream identity, last included revision and snapshot format version. Capture the state and its revision consistently. Reject a snapshot from a different history even if its physical position matches.

Suppose format v1 captures revision 800 and the stream now ends at 850. A v2 reader that supports v1 can load it and replay revisions 801 through 850. Compare its decisions with full replay. If the reader cannot decode v1, rebuild from retained events and write a v2 snapshot. If earlier events are unavailable, use a verified conversion or restore the missing history before resuming writes.

A format change can preserve the same logical stream. If the business identity or ordering contract changes too, define the migration between histories and test outstanding retries across that boundary.

## Snapshot cleanup

Choose the cleanup policy according to what recovery and audit still require.

- **Complete event log.** A disposable snapshot can be rebuilt. Test recovery without it before discarding older versions. Keep a compatible copy if rollback depends on one.
- **Archived history.** Keep the snapshot near active data and test a restore from the archive. Include retrieval time in the recovery target and verify access to the original facts for audit.
- **Pruned history.** A checkpoint at revision 800 becomes essential if events through 800 are removed. Before pruning, verify a durable backup and restore through 850 using that checkpoint and events 801 through 850. Test that a missing revision blocks recovery. The checkpoint alone cannot reproduce the individual facts needed for an audit.
