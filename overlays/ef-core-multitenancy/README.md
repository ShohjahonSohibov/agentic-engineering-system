# EF Core multitenancy overlay

## Invariants

- Tenant context is established before any tenant-scoped query or write.
- Tenant-owned entities implement the project's tenant marker and index conventions.
- Query-filter bypass is explicit, narrow, and restores soft-delete and authorization predicates.
- Raw SQL, caches, jobs, uniqueness constraints, and administrative paths preserve isolation.
- Tests attempt cross-tenant reads and writes, not only same-tenant happy paths.

Choose either centralized query filters or explicit repository scoping as the project source of truth;
do not silently mix both models.
