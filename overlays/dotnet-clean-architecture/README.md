# .NET Clean Architecture overlay

Use when a .NET service separates Domain, Application, Infrastructure, and API layers.

## Invariants

- Domain depends on no outer layer.
- Application defines use cases and ports; it does not depend on provider implementations.
- Infrastructure implements ports and owns external persistence/provider mechanics.
- API translates transport concerns and composes dependencies; it does not own business rules.
- Dependency injection registration is explicit and unique.

## Required evidence

Build the solution, run affected unit and integration tests, inspect project references, and prove the
changed dependency direction. Project-specific Result, validation, and authorization conventions belong
in the local project profile.
