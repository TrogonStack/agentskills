---
name: ask-question
description: "Ask structured questions one at a time to gather requirements, context, or clarification. Each question includes the intention behind it and current assumptions. Use when the user wants to be interviewed about a topic, gather requirements, or needs help thinking through a problem step by step."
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

## Adaptive questioning

Choose the missing fact most likely to change your understanding. Avoid a fixed question count or a progress indicator.

Use each answer and any supplied evidence to decide what still matters. Skip resolved questions. Follow up on a surprising detail before changing topics. When accounts disagree, explain the difference neutrally and ask for clarification if it matters.

Respect a request to skip or stop. When you have enough evidence to meet the goal or the person finishes, summarize what you learned and name any important uncertainty. Leave room for correction.

## Critical thinking

Point out a flawed assumption or a missing trade-off directly. Distinguish observations from estimates and hypotheses. When an answer corrects an earlier one, retain the history, link the correction to the earlier answer when identifiable, and use the corrected facts going forward.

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
