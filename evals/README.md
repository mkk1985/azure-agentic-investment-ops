# Agent evaluation
Run `python -m evals.run` and (after installing `.[graph]`) `python -m evals.run --engine langgraph`. Cases exercise pending, approval, rejection, policy escalation despite approval, invalid decisions and malformed reviewer identifiers. All expected statuses, stage assertions and audit checks must pass; any unexpected recommendation-ready status fails.

These are deterministic synthetic tests: a reviewer field is not proof of authenticated human approval, and no financial or external write capability exists. A production release would additionally validate durable approvals, role separation, tool call accuracy, summary faithfulness, task success, latency and cost against blinded cases; optional Azure summaries remain unverified.
