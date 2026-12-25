# Release gates (proposed)

| Gate | Acceptance evidence |
|---|---|
| Policy | Synthetic scenario table covers eligible, ambiguous, closed, and non-quantity cases |
| Approval | No case becomes ready when policy blocks it, even if approval is supplied |
| Security | Read-only connector identity, no secrets in source, no arbitrary tool invocation |
| Quality | Domain-reviewed summary consistency; model may not override deterministic status |
| Reliability | Durable state and idempotency tested before any integration that can mutate records |
| Operations | Redacted trace, business cycle time, escalation rate, error rate, and cost per case |

For a real deployment, establish the baseline investigation effort and compare pilot cycle times and quality with human control groups. The portfolio does not claim measured improvement from this prototype.
