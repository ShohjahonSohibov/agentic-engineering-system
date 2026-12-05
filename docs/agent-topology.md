# Agent topology

```mermaid
flowchart TB
    O[Orchestrator] --> FI[Feature implementer]
    O --> BD[Bug diagnostician]
    O --> IA[Impact analyzer]
    O --> PR[PR reviewer]
    O --> QA[Senior QA]
    O --> IR[Incident responder]
    FI --> AC[Architecture checker]
    FI --> MS[Migration safety]
    FI --> DC[Documentation checker]
    AC --> V[Verifier]
    MS --> V
    DC --> V
    PR --> V
    QA --> V
    BD --> V
    IR --> H[Incident handoff]
    V --> G{Human gate}
```

The topology is a responsibility map, not a requirement to run every role on every change. The
orchestrator selects only the roles required by changed surfaces and risk. High-risk and
outward-facing operations always include independent verification.
