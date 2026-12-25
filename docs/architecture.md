# Architecture and threat boundaries

| Component | Implemented behavior | Production evolution |
|---|---|---|
| Evidence tool | Read-only bundled JSON lookup | Authenticated read-only source connectors, evidence lineage, freshness checks |
| Policy router | Fictional quantity/category/source rules | Versioned rules approved by domain/risk owners |
| Model | Optional Entra-authenticated Azure OpenAI summary | Evaluate structured factuality; prompt/version registry; redaction and quotas |
| Human review | Simulated CLI input | Authenticated reviewer, separation of duties, durable case-version-bound approval |
| Audit | In-memory JSON stage/outcome | Durable append-only events, correlation IDs and retention policy |
| Action boundary | No external write | Separate allowlisted action service requiring authorization and idempotency |

Failure policy: missing or contradictory evidence escalates; unknown cases fail; a rejected or pending case never becomes ready. The optional model is not an authorization actor. Avoid including restricted data in model context. A local success is not evidence of regulatory compliance.

References: [LangGraph overview](https://docs.langchain.com/oss/python/langgraph/overview); [Azure agent orchestration patterns](https://learn.microsoft.com/azure/architecture/ai-ml/guide/ai-agent-design-patterns); [Azure AI design principles](https://learn.microsoft.com/en-us/azure/well-architected/ai/design-principles).
