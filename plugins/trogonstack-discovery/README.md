# TrogonStack Discovery

Investigate business problems, current workflows, stakeholders, rules, constraints and success measures through interviews or existing evidence.

```sh
claude plugin install trogonstack-discovery@trogonstack
```

Each skill works on its own. Pick the one that fits the question. You can interview someone, summarize supplied notes, or do both. No project directory, file access or other plugin is required.

| Skill | Try asking |
| --- | --- |
| [discover-business-problem](skills/discover-business-problem/SKILL.md) | “We need a dashboard. Interview me about the incident that prompted the request.” |
| [discover-current-state](skills/discover-current-state/SKILL.md) | “Trace the last return through support and finance using these notes. Where did it wait?” |
| [discover-stakeholders](skills/discover-stakeholders/SKILL.md) | “Who can approve a refund and who deals with a rejected one?” |
| [discover-business-rules](skills/discover-business-rules/SKILL.md) | “Compare these refunds against our policy. Which exceptions remain unexplained?” |
| [discover-constraints](skills/discover-constraints/SKILL.md) | “Which launch dates are commitments, and what evidence supports them?” |
| [discover-success-metrics](skills/discover-success-metrics/SKILL.md) | “How could we tell if the new process actually gets money back to customers sooner?” |

For a longer conversation, start with one actual case and follow the most important uncertainty. If the next question concerns a different topic, use the corresponding skill with the evidence already gathered. A host can supply its own response format and use [Ask](../trogonstack-ask/README.md) to manage the interview.
