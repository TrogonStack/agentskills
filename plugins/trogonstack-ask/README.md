# trogonstack-ask

- [ask-question](skills/ask-question/SKILL.md) gathers requirements and context through one question at a time.
- [socratic-tutor](skills/socratic-tutor/SKILL.md) starts a tutoring session when you ask to learn or practice a topic. Try “Quiz me on database indexes.” During the session, say “show progress” to see which topics you can handle independently.

```bash
claude plugin install trogonstack-ask@trogonstack
```

Ask works in plain chat. In a writable Git project, it keeps a Markdown transcript by default. Say “keep this in chat” to skip the file. An application that already records answers can declare host-managed storage and supply its own response format.
