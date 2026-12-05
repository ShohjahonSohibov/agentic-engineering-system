# Feature lifecycle

```mermaid
flowchart LR
    I[Intake] --> C[Clarify]
    C --> M[Domain model]
    M --> P[PRD and ADR]
    P --> Q[Pre-code challenge]
    Q -->|Rework| C
    Q --> S{Approve specification}
    S --> B[Branch or worktree]
    B --> T[Red → Green → Refactor]
    T --> L[Local gates]
    L -->|Fail; capped retries| T
    L --> V[Independent verification]
    V -->|Fail| T
    V --> O{Approve PR creation}
    O --> X[PR CI and ephemeral environment]
    X --> E[Acceptance verification]
    E -->|Fail| T
    E --> R[Human review]
    R --> G{Approve merge}
    G --> D[Deploy development]
    D --> DV[Development verification]
    DV -->|Fail| F[Forward-fix or revert]
    F --> T
    DV --> ST[Promote to staging]
    ST --> SV[Smoke and soak]
    SV -->|Fail| F
    SV --> PG{Authorize production}
    PG --> PR[Preflight and deploy]
    PR --> SO[Verify and soak]
    SO -->|Rollback trigger| RB[Rollback and handoff]
    SO -->|Clean| CL[Evidence, comment, truthful state]
```

Each phase reads observable state and records evidence, making the lifecycle resumable across
sessions and asynchronous review. Retry loops default to three honest attempts at the same failure;
the project profile may lower that cap for risky operations.
