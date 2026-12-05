---
name: audit-dead-code
description: Produce a citation-backed deletion plan for suspected dead code without deleting it.
---

# Audit Dead Code

For each candidate, prove both absence of live references and absence of runtime/configuration reach.
Check reflection, serialization, dependency injection, jobs, migrations, scripts, and external entrypoints.

Complete with KEEP, DELETE, or INVESTIGATE per candidate and file-and-line evidence. Do not modify code.
