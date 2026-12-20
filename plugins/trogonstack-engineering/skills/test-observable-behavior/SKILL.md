---
name: test-observable-behavior
description: Write or review tests that catch regressions and survive refactoring. Use when choosing assertions, replacing brittle mocks, or checking whether a test detects a specific defect with a targeted mutation.
---

# Test observable behavior

Name the promise a caller relies on. Choose a concrete input and starting state that distinguish the promised outcome from a plausible defect. Derive the expected result from the requirement, independently of the code under test.

## Choose the observation

Exercise the interface the caller uses. Assert the returned value, the error a caller handles, a state change visible on a fresh read, or an effect at an external boundary.

Check calls to another component only when the interaction itself is part of the contract. For example, if a payment must be submitted once, check the recipient, amount and number of submissions at a fake payment gateway.

Suppose a theater has one seat left. Reserve it and query availability from another session. Expect zero seats. A test that checks only the booking confirmation could pass even if the reservation was never saved.

## Challenge the test

**Would a refactor break the test?** The seat test should still pass if availability changes from a stored counter to a calculation over bookings. If the test depends on a private helper, internal call order or storage layout, move the assertion to the observable result. When a refactor is part of the task, run the same test before and after it.

**Would a regression escape?** When edits and execution are in scope, run a focused mutation check if safe and practical. For a read-only review, describe the defect and the expected failure without making changes.

1. Work in an isolated copy that includes current edits, or preserve the starting state so you can undo only your change. Run the focused test. If it already fails, resolve or report the baseline failure before proceeding.
1. Temporarily introduce one defect in the implementation. For example, skip saving the reservation. Rerun the same test unchanged. Confirm the test actually ran against the modified code.
1. Count the regression as caught only if the failure demonstrates the broken promise. In the booking example, the fresh query should report one seat available when the test expects zero. A build error, setup failure or unrelated timeout leaves the result inconclusive.
1. Even on failure, undo only the mutation, verify that existing work is intact and rerun the original test. Investigate any failure that persists after restoration before attributing it to the mutation.

## Check the evidence

- [ ] A behavior-preserving refactor can keep the same assertions. Distinguish a proposed refactor from one you ran.
- [ ] For a detected regression, name the defect, test and relevant failure, including the expected and actual results.
- [ ] If the test passed, check whether the mutation can violate the promise. If it preserves the behavior, choose a different defect. For a genuine miss, strengthen the input or assertion and repeat the check when in scope.
- [ ] Label skipped or inconclusive checks and explain what prevented a verdict.
