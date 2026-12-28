# Partitioning NATS traffic and storage

Trace two messages for the same key and one for a different key. Identify where each is routed, stored and applied. Change only the layer that needs to scale.

## When workers need affinity

A Core queue group distributes messages among members. With a shared JetStream pull consumer, successive messages for the same key can also reach different workers. Neither arrangement pins a key to one worker.

If processing must be serial per key, route all work for each key to a single active worker that processes it sequentially, or enforce the order at the shared state boundary with conditional writes. Check how another worker or a redelivery could race an unfinished operation.

## When routing needs a partition token

Use a stable token only where subscriptions or routing need it. For example, in a server subject mapping from `work.*.*` where the first wildcard captures the key and the second captures the action, a destination of `routed.{{partition(16,1)}}.{{wildcard(1)}}.{{wildcard(2)}}` selects a bucket from the key alone. The example bucket count is independent of worker count.

Changing the bucket count can remap existing keys. Keep the mapping stable while moving worker assignments, or handle a mapping change as a migration. Verify actual mapped subjects, stream filters and permissions with the target server. Prevent publishers from bypassing the mapping by writing directly to internal routes.

## When storage needs to move

JetStream places a stream and its replicas as a unit. A partition token inside one stream can help distribute processing while all keys still share that stream's storage. If storage must move independently, group compatible keys into streams with disjoint capture filters. Check retention, placement constraints and load from the busiest key.

Distinguish moving an existing stream from copying data to a new stream. For a replacement stream, define how to stop stale writers, verify the copied history, resume each consumer and handle retries across the cutover. Stream sequence numbers and duplicate tracking are scoped to their stream. Preserve logical operation IDs across retries.

Exercise a delayed old writer, a lost publish acknowledgement and a redelivery during the move. Verify the resulting effects and per-key order, then confirm unrelated keys can still progress.
