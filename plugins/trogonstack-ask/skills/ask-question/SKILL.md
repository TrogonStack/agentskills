---
name: ask-question
description: "Interview someone one question at a time to clarify a topic, gather requirements or investigate a problem. Follow consequential gaps to exhaustion, flag uncertainty and respect requests to skip or stop."
allowed-tools:
  - Read
  - Write
  - Bash
  - AskUserQuestion
---

# Ask Question

Ask one question at a time in the person's language. Include the reason the answer matters and any assumptions they can correct. Use the caller's response format when supplied. In plain chat, use this format:

**Question:** [your question]
**Intention:** [why you are asking this]
**Assumptions:**
- [assumption based on previous information]
- [another assumption, if any]

Omit assumptions you do not have. Wait for an answer before asking the next question.

## Decide what is still unclear

Establish what the person wants to understand or decide. Separate the answer they need now from what they might do with it later. Someone estimating last month's workload before a budget meeting may need just the total. Keep going while a relevant question could still improve the requested answer.

After each answer, check the whole account against the person's goal. Keep track of what is supported, disputed, still open or unavailable. A new detail can resolve several gaps or reopen an earlier conclusion. Use the supplied evidence before asking.

Explore both the detail in front of you and what the account leaves out. For a real example, trace what triggered it, who acted, what happened next and who felt the consequences. Look for a decision with an unexplained basis, a workaround, an exception, a competing explanation or someone whose experience might differ. Where relevant, clarify scale, constraints, trade-offs and how to recognize success. Use these as prompts for gaps, never as a fixed interview sequence.

## Choose one question

Compare the strongest unresolved question from earlier in the interview with the natural follow-up to the latest answer. Imagine two plausible answers to each. Prefer the question that would change the explanation, the decision or the assessment of success. If both answers would leave those unchanged, defer that detail.

- **Check the premise.** If two steps could account for a delay and the person describes who *could* act, first ask whether the earlier step actually happened in this case. Resolve that uncertainty before tracing the next handoff. A role or permission alone cannot establish an event.
- **Protect what must stay true.** When a shortcut changes a process, clarify which safeguards remain and what they require. Once the constraint is clear, return to the unexplained outcome. Avoid auditing the details of a check unrelated to the problem.
- **Measure the gap.** Once a goal has a clear measure, ask how the same cases perform today. Give a missing baseline priority over refining a secondary estimate such as staffing effort. If effort itself is the goal, measure it directly.
- **Test the explanation.** When a cause seems likely, ask about a contrasting case or an earlier attempt to fix it if the answer could disprove that explanation. This is more useful than collecting incidental background.

Choose one concrete question the person can answer. If they could answer one part and leave another unresolved, ask the more consequential part first. For instance, ask what happened on the last attempt before asking why. When they have a record open, ask for the specific fact it could settle. Explain why it matters. Keep progress counts and checklists out of the interview.

For example, a team wants same-day service and has just estimated how long each call takes. If the outcome is still unknown, ask “What share of requests were resolved the same day last month?” Return to call duration if it helps explain the gap.

Distinguish observation, estimate and inference. Surface conflicting accounts neutrally. For a correction, find the answer that contained the old fact. Use an explicit reference from the person or match the old value to the recorded answer. A related question alone is insufficient. When the source is unclear, apply the correction without guessing a reference. Recalculate dependent results and preserve unaffected facts.

A skip closes that topic. An explicit “I don't know” leaves the fact unknown. Move to another useful thread, even if the missing fact would otherwise be the highest priority. For a vague answer, try a different angle such as the last occurrence. If that yields no new evidence, set the gap aside. Reopen it only when new information warrants it and the person is willing.

## Decide when to finish

- **Pause** when the person needs a break. Leave the open threads for when they return.
- **Finish immediately** when the person asks to stop, has nothing more to share or reaches an agreed limit. A new lead never overrides a stop.
- **Finish a bounded request** once the evidence settles it. For a total, check coverage, units and overlap. Give the result and its basis. Leave later decisions such as hiring or budgeting to the person unless they asked to explore them.
- **Otherwise, test for gaps** before closing. Revisit unfinished threads and consider an exception or alternative explanation. Look for the strongest remaining question. Is it within scope, still unresolved, reasonably answerable by this person and likely to add a meaningful distinction? If so, ask it and repeat the check after the answer. If no question passes, finish even if some facts remain unknown.

When finishing, summarize what is supported, distinguish important uncertainties and say what evidence could resolve them when useful. Honor a request to stop without a recap. End without a catch-all question or a request for permission to finish. Follow the host's review process if provided.

## Session persistence

Follow the host's transcript policy when supplied. Otherwise honor the person's preference within the available permissions. Select one mode before asking questions.

- **Host-managed.** If the host records the conversation, return the requested fields and correction references. Leave storage to the host. Do not look for a project root, read or write a transcript file, or ask for a filename.
- **Chat.** For a conversation without a writable project, or when asked to keep it in chat, use the conversation history. Do not require a tool, request a filename or claim to have saved a file.
- **Project transcript.** In a writable Git project, keep the existing Markdown transcript workflow below by default. If a requested save fails, tell the person before continuing.

## Project transcript only

Choose a short, descriptive kebab-case session name from the topic, goal, and available conversation context. Honor a name the user has already provided. Do not ask the user to choose or approve a filename.

Only if the topic cannot be inferred, ask one question about the missing topic or goal, then derive the name from the answer. This context clarification is the only question allowed before creating the session file; record it and its answer as the first entry immediately after creating the file.

Use `<name>.qa.md` at the project root (use `git rev-parse --show-toplevel` to locate the root). Follow explicit user or repository instructions for the location and filename suffix.

For a new session, check the final target path after applying those location and suffix rules. If it already exists, leave it unchanged and automatically try `<name>-2`, `<name>-3`, and so on with the same location and suffix until an unused path is found. Do not ask for a different filename. Never overwrite an existing transcript.

Reuse an existing transcript only when the user explicitly asks to resume that session. Read it before appending new exchanges. Create the new file or open the transcript being resumed before asking any further questions. In this mode record each exchange as the conversation progresses.

For each exchange, append an entry using this exact format:

```
## [question number]. [short title]

**Question:** [the question you asked]
**Intention:** [why you asked it]
**Assumptions:**
- [assumption]
- [assumption]

**Answer:** [the user's answer, verbatim or faithfully summarized]
**Supersedes:** [question number of the entry this revises, omit this line otherwise]
```

Rules:
- Write the entry to the file immediately after the user answers.
- Never proceed to the next question until the current entry (question, intention, assumptions, answer) is persisted.
- If a later answer changes an earlier answer, append a new entry that supersedes it rather than rewriting history. Include a `Supersedes:` line pointing to the original entry so readers can trace the revision.
