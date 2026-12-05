# Human gates

Human approval is required immediately before an action that changes external state or creates a
new review/deployment obligation.

| Gate | Agent may prepare | Human authorizes |
| --- | --- | --- |
| Specification | PRD, ADR, open questions | Scope and acceptance criteria |
| PR creation | Diff, local evidence, draft body | Publishing the branch/PR |
| Merge | CI/review status and deploy model | Merge and resulting deployment |
| Environment mutation | Plan, command, rollback | The mutation itself |
| Production | Preflight, change plan, evidence | Production-targeting action |

Approval is specific to the described action. It does not authorize later merges, additional
environments, broader data mutation, or unrelated follow-up work.
