# Agentic Engineering System

A portable, evidence-driven operating system for shipping software with coding agents.

The system treats agents as bounded engineering roles, not autonomous personalities. An
orchestrator sequences work, specialists perform narrow tasks, an independent verifier proves
claims, and humans authorize outward-facing actions. Project knowledge is supplied through
overlays instead of copied into every prompt.

## What is included

- 19 canonical agent contracts covering planning, implementation, review, delivery, and operations.
- Composable skills for the full feature lifecycle, debugging, release, and incident work.
- Human gates for PR creation, merge, deployment, and other externally visible actions.
- Tool-neutral templates and project overlays.
- Codex and Claude Code adapters generated from the canonical definitions.
- A fictional order-service example. It contains no private source code or operational data.

## Control loop

```mermaid
flowchart LR
    H[Human objective] --> O[Orchestrator]
    O --> S[Specialist]
    S --> G[Automated gates]
    G --> V[Independent verifier]
    V -->|FAIL| S
    V -->|PASS with evidence| A{Human authorization}
    A -->|Approve| E[External action]
    A -->|Reject| O
    E --> R[Runtime verification]
    R -->|Green| D[Evidence and truthful state]
    R -->|Red| F[Forward-fix or rollback]
    F --> O
```

Start with [the system overview](docs/system-overview.md), then configure
[`templates/project-profile.json`](templates/project-profile.json). The complete inventory is in
[`docs/catalog.md`](docs/catalog.md).

## Design constraints

1. Canonical behavior lives once. Runtime-specific files are generated adapters.
2. The implementer never certifies its own work.
3. “Green” means the evidence proves the claim, not merely that a command exited zero.
4. Ticket and release state must match deployed reality.
5. Mutations outside the working tree require explicit authorization at the action boundary.
6. A failed loop has a retry cap and an escalation path.

## Non-goals

- A framework that lets agents deploy without human control.
- A dump of personal dotfiles, histories, memories, credentials, or private project prompts.
- A vendor-specific replacement for engineering judgment.

## License

New material in this repository is MIT licensed. External ideas are acknowledged in
[`NOTICE.md`](NOTICE.md); third-party skill text is not vendored.
