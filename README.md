# Azure Agentic Investment Operations

[![CI](https://github.com/mkk1985/azure-agentic-investment-ops/actions/workflows/ci.yml/badge.svg)](https://github.com/mkk1985/azure-agentic-investment-ops/actions/workflows/ci.yml)

**Kalyan Maruvada | Enterprise Agentic AI & Technology Leadership Portfolio**

This independent synthetic prototype demonstrates a bounded, read-only exception-investigation workflow for investment operations. It models evidence collection, deterministic policy decisions, escalation, a simulated reviewer decision, and an auditable state graph. No employer code, production systems, real instruments, or trading operations are involved.

```mermaid
flowchart LR
  A[Synthetic exception] --> B[Read-only case evidence]
  B --> C{Deterministic policy}
  C -->|Eligible| D[Draft recommendation]
  C -->|Missing evidence or policy exception| E[Escalate]
  D --> F{Simulated reviewer}
  F -->|Pending| G[Await review]
  F -->|Reject| H[Rejected]
  F -->|Approve| I[Recommendation ready]
  E --> J[Audit trail]
  G --> J
  H --> J
  I --> J
  J --> K[No external write]
```

## Run offline

```bash
python -m investment_ops EX-101
python -m investment_ops EX-101 --decision approve --reviewer demo
python -m investment_ops EX-102 --decision approve --reviewer demo
python -m unittest discover -s tests -v
```

EX-101 produces a draft awaiting review; an explicitly simulated approval marks the recommendation ready. EX-102 escalates despite an approval input because policy criteria fail. These flags are **not** authenticated or durable approval; the demo never writes to a ledger or case-management system.

## LangGraph engine

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[graph]'
python -m investment_ops EX-101 --engine langgraph
python -m unittest discover -s tests -v
```

The optional LangGraph engine uses real state nodes, a conditional edge and terminal audit. The local deterministic engine uses identical node functions. Production requirements would add durable checkpoints, signed review tied to case version, idempotency keys, identity-verified role separation, and immutable audited approvals.

## Azure OpenAI (optional explanatory summary)

Install `pip install -e '.[azure]'`, use `az login` in a sandbox or `AZURE_AUTH_MODE=managed_identity` on Azure, set `AZURE_OPENAI_ENDPOINT=https://<resource>.openai.azure.com` and `AZURE_OPENAI_DEPLOYMENT=<model-deployment>`. Grant the runtime identity Cognitive Services OpenAI User. Then execute:

```bash
python -m investment_ops EX-101 --azure-summary
```

Azure calls may incur cost. The unverified model summary is generated **after** the policy decision; it cannot modify workflow state, select external tools, bypass authorization or trigger a trade. No live Azure run is claimed.

## Why this design

Regulated financial operations benefit from deterministic controls surrounding nondeterministic model outputs. A bounded single workflow is easier to test and audit than an unconstrained swarm; use extra agents only when evidence shows the additional complexity improves task performance. See [architecture](docs/architecture.md) and [release gates](docs/acceptance.md).

**Portfolio capabilities:** Azure OpenAI, LangGraph stateful orchestration, bounded agents, financial-services workflow design, governance, human review, test-driven engineering.

## Automated release evaluations

The automated release gate runs `python -m evals.run` against 11 labeled synthetic situations, including policy bypass attempts, invalid reviewer input, escalation and audit invariants. CI also runs the same cases on the optional LangGraph engine. See [evals](evals/README.md).

See [validation status](VALIDATION.md) for the executed baseline and limitations.
