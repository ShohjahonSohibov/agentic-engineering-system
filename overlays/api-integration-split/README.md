# Public API / integration worker overlay

This fictional topology separates a public request boundary from a private integration worker.

```mermaid
flowchart LR
    X[External provider] --> API[Public API]
    API -->|Authenticated internal request| W[Private integration worker]
    W --> P[Provider connectors]
    W --> DB[(Tenant-aware database)]
    W -. forbidden reverse dependency .-> API
    X -. no direct ingress .-> W
```

The public API owns ingress, authentication, and client-facing availability. The worker owns provider
connectors and asynchronous integration work. Runtime verification must prove both the allowed path and
the absence of the reverse dependency.
