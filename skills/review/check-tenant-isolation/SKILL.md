---
name: check-tenant-isolation
description: Audit changed queries, entities, jobs, raw data access, caches, and administrative paths for cross-tenant leakage.
---

# Check Tenant Isolation

Trace tenant context from entrypoint to persistence. Check global filters, filter bypasses, raw SQL,
background jobs, cache keys, uniqueness, and privileged cross-tenant paths.

Complete when every changed data path has an isolation verdict and an executable test or cited guard.
