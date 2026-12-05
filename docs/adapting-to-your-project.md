# Adapting the system

1. Copy `templates/project-profile.json` and describe commands, protected branches, production
   patterns, approval gates, and invariant checks.
2. Select the smallest relevant overlays. Do not duplicate their rules in agent prompts.
3. Add project invariants as executable checks where possible.
4. Generate runtime adapters and review their tool permissions.
5. Test the feature lifecycle on a fictional or low-risk change before enabling deployment skills.

Rules discovered through incidents belong in the project overlay only when they express a durable
invariant. One-off incident details belong in a private postmortem, not in a reusable public skill.
