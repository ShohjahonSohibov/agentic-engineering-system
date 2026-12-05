# System overview

The system separates stable engineering policy from changing tool syntax.

```mermaid
flowchart TB
    Objective[Human objective] --> Contract[Operating contract]
    Contract --> Router[Orchestrator]
    Profile[Project profile] --> Overlay[Project overlay]
    Overlay --> Router
    Router --> Roles[Bounded agent roles]
    Roles --> Skills[Composable skills]
    Skills --> Tools[CLI, APIs, repositories, CI]
    Tools --> Evidence[Builds, tests, diffs, logs, runtime probes]
    Evidence --> Verifier[Independent verifier]
    Verifier --> Gate{Human gate}
    Gate --> Delivery[Delivery or mutation]
```

## Layers

1. **Operating contract** — authorization, evidence, safety, and reporting rules.
2. **Project profile** — repository commands, branch model, environments, and ownership.
3. **Overlay** — domain invariants and stack-specific checks.
4. **Agents** — responsibility boundaries and handoffs.
5. **Skills** — repeatable processes with explicit completion criteria.
6. **Adapters** — runtime-specific packaging generated from canonical definitions.

The architecture is intentionally asymmetric: workers can propose, implement, and gather evidence;
only the verifier can issue a verification verdict, and only the human can authorize an external
mutation.
