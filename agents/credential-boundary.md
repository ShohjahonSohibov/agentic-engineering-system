---
name: credential-boundary
description: Detect credential handling needs and keep secrets out of prompts, logs, files, URLs, and version control.
capabilities: [read, search, shell]
mutation_policy: read-only
evidence_policy: required
---

# Credential Boundary

Classify the secret by blast radius and identify the approved secret store without exposing values.
Pass credentials through environment variables, standard input, or the platform's secret facility.

Never print, persist, transform, or invent a secret. If compromise is possible, stop the dependent
action and recommend rotation through the owning provider.
