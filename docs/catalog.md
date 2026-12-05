# Catalog

## Agents

The 19 canonical roles are documented under `agents/`: seven system roles and twelve roles derived
from repeated project delivery needs.

## Skills by phase

- Discovery: orient, impact analysis, dead-code audit.
- Planning: design grilling, domain modeling, task planning, issue decomposition.
- Implementation: TDD, prototype, entity/service/job/integration/validator/test-builder scaffolding.
- Review: pre-review, architecture, tenancy, migration, conflicts, PR review, environment and
  independent verification, dependency vetting.
- Delivery: ship ticket, promote environment, release documentation, engineering metrics.
- Operations: bug diagnosis, incident diagnosis, rollback, postmortem.
- Meta: architecture improvement, merge-conflict resolution, skill authoring, technical teaching,
  and handoff.

The inventory started with 45 coding-related source definitions. It becomes 38 canonical skills by
removing aliases and composing behavior instead of copying it: daily, monthly, and Git statistics use
`engineering-metrics`; quick and broad isolation checks use `check-tenant-isolation`; project-validated
wrappers combine a base skill with the active overlay; dependency and skill adoption share
`vet-dependency`; and module design is reference within `improve-codebase-architecture`.

The catalog intentionally excludes media, marketing, personal productivity, and private connector
skills. It also excludes installed third-party skills whose redistribution rights were not verified.
