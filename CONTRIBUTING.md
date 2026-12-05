# Contributing

Keep the system portable and evidence-driven.

1. Change canonical definitions under `agents/` or `skills/`; do not hand-edit generated adapters.
2. Put project-specific rules in an overlay.
3. Give each skill a discriminating trigger and checkable completion criterion.
4. Preserve authorization boundaries. A skill may prepare an action but must not silently authorize it.
5. Add no private examples or third-party text without a verified redistribution license.
6. Run the repository validation and public-content audit before opening a PR.

Prefer one source of truth over parallel vendor-specific prompts. A new agent must own a distinct
responsibility; a new skill must represent a distinct invocation or sequence boundary.
