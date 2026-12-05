# GitHub Actions overlay

Treat workflow files on the live target branch as the deployment source of truth. Before merge or
promotion, resolve:

- triggering branches and events;
- required jobs and environments;
- whether PR creation deploys a shared or ephemeral slot;
- whether merge deploys development, staging, or production;
- artifact-to-revision traceability;
- concurrency and cancellation behavior;
- rollback mechanism.

Do not infer deployment behavior from workflow names or stale local branches.
