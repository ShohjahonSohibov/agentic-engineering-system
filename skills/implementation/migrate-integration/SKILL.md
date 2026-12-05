---
name: migrate-integration
description: Move an integration across module or service boundaries while preserving contract behavior and dependency direction.
---

# Migrate Integration

Capture the current contract and traffic path. Introduce the destination behind a compatibility seam,
verify dual or shadow behavior when appropriate, switch ownership, then remove the old path only after
runtime evidence.

Complete when dependency invariants pass, rollback is defined, and no live caller reaches the removed
path.
