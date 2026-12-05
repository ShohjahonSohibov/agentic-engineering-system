# Fictional order service

`acme-orders` demonstrates the system without representing a real company or repository.

The service accepts public order requests, stores tenant-owned orders, and asks a private fulfillment
worker to contact a fictional carrier. The example exists to demonstrate architecture checks, TDD,
multitenancy, background jobs, environment verification, and human gates.

```mermaid
flowchart LR
    Client --> API[Order API]
    API --> DB[(Orders)]
    API --> Queue[Outbox]
    Queue --> Worker[Fulfillment worker]
    Worker --> Carrier[carrier.example]
```

No executable production service or credentials are included. The scenario is intentionally small so
readers can adapt the operating system without copying an application architecture.
