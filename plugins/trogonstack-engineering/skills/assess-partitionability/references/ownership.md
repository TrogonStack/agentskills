# Moving and recovering state

Trace one successful operation across a move. A new route tells a caller where to try. It cannot prevent a delayed write at the previous owner.

## Preserve the guarantee

For exclusive writers, identify the mechanism that rejects stale commits at the point of mutation. Examples include a storage check against the current ownership generation or a verified write pause at the source before the destination opens. A cached route or an expired lease observed by the new owner alone leaves a race.

Identify the last accepted change at the source. Transfer the state, ordering position and retry results required by the contract. Verify the destination through that boundary before allowing it to take over. If the boundary cannot be established, explain what must wait or be reconciled.

For systems that intentionally accept concurrent writes, show how the merge preserves the rule under duplication and reordering. Convergence alone cannot undo an external action already taken twice.

## Exercise the failure that matters

| Interruption | Observable check |
| --- | --- |
| The reply is lost immediately before the move | Retry the same logical request at the destination. Check the caller's result and count committed effects. |
| A paused writer resumes with an old route | Deliver its delayed write after takeover. Check that no conflicting decision becomes visible. |
| A restore omits the last acknowledged change | Compare against evidence outside the restored copy. A gap-free prefix can still be incomplete. |
| One owner is unavailable | Identify which unrelated operations still succeed and which depend on shared coordination or recovery. |
| The destination accepts writes before rollback | Preserve those writes through a reverse handoff or reconcile them before reopening the source. |

Choose checks that match the promised durability and availability. Distinguish observed results from proposed tests.
