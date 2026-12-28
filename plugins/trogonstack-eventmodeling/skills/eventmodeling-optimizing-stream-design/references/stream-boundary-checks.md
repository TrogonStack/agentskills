# Testing stream boundaries under load

Use the smallest check that could change the decision. Keep the rate of new keys separate from the rate of events for one key.

## Choose the next check

| Observation | Check | Possible action |
| --- | --- | --- |
| A long history meets the replay and recovery targets | Does it still represent one decision boundary? | Keep the stream intact if it does. |
| Replaying history delays commands | Measure load and fold time on representative histories. | Compare snapshot plus tail replay with full replay. |
| Readers repeatedly scan many streams | What freshness does the reader require? | Use a projection when its lag is acceptable. |
| Independent commands contend on one stream | Try simultaneous decisions against the proposed split. | Split only if every shared rule still has an owner. |
| One ordered key saturates its writer | What work can happen outside the ordered decision? | Move independent work off the writer and measure again. |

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

## Testing lifecycle changes

- **Shopping carts.** If abandonment ends the lifecycle, separate inactive carts. Try resuming one before deciding where its history belongs.
- **Accounts.** Compare full replay with a snapshot at 5,000 events. Check that balances and pending holds carry across periods and that an audit can reconstruct a past balance.
- **Loans.** Compare payment replay at 5,000 events across candidate groupings by product, period or status. Try a correction that reopens a completed loan. Active and completed loans can be separate views of the same history.
- **Data collections.** Try concurrent writes for different data types, time periods or processing stages. Identify shared limits before separating writes. A combined query can use a projection when its freshness allows.
