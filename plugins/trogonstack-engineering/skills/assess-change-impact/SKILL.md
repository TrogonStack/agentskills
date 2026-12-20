---
name: assess-change-impact
description: Assess what a proposed change could break beyond the diff. Use when reviewing downstream compatibility, tracing indirect consumers, or checking whether a refactor, migration or rollout preserves behavior that other systems rely on.
---

# Assess change impact

Compare the proposed behavior with the version consumers use today. Identify who can observe a difference and under what conditions. A consumer can break even when the behavior it relies on was never documented.

## Trace the dependency

1. Start with the changed output, side effect or timing. Use the project's dependency graph where available. Follow callers and data flow until you reach a decision or result that could change.
1. Follow the contract across boundaries. A reader in another language may depend on a serialized field, a configuration default or a stored value without referencing the producer by name. Check the version actually in use. A search with no matches leaves external use unknown.
1. Identify which combinations can occur during rollout and rollback. An older reader may receive new output, and a new reader may encounter data written before the upgrade.

## Check the assumption that matters

Prioritize paths by how likely they are to run and the cost of a wrong result. State what must hold for each consequential path to remain safe. Choose an input that would expose a false assumption.

For example, a directory service proposes dropping leading zeros from room codes. The change assumes that `"007"` and `"7"` identify the same room. Encode room `"007"` with both versions and pass each result to the booking system's actual lookup against a test directory. Compare the room selected, even if both lookups succeed.

When safe and within scope, run the smallest local comparison that exercises the actual consumer. Hold unrelated inputs and settings constant. Record the command or test, versions and observed outcomes. A check against a substitute establishes only how the substitute behaves.

Respect review constraints. If you cannot run the comparison, explain what the source establishes and describe the check that would settle the remaining question. Distinguish a predicted outcome from an observed one.

## Report the impact

Lead with the consequence most likely to change the decision. State the assumption you checked and cite the source locations or observations that connect the change to the consumer. Separate the findings by evidence.

- **Confirmed impact.** Name the affected consumer, triggering condition and changed outcome. Give a reproduction or a decisive source trace. If the intended behavior is unclear, leave the question of whether this is a defect open.
- **Cleared paths.** Explain why the behavior holds for the inputs, versions and configurations checked. Keep the conclusion within those bounds.
- **Unresolved risks.** State the missing evidence, what could go wrong and the smallest check or mitigation needed before rollout.
