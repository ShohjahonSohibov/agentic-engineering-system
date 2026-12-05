# Background jobs overlay

Every job declares:

- ownership and registration;
- tenant or security context;
- idempotency boundary;
- concurrency policy;
- retry, timeout, and dead-letter behavior;
- telemetry and alerting;
- recovery and replay procedure.

Verification must cover duplicate delivery, partial failure, overlapping execution, and restart
recovery. A job that compiles but is not registered is a failed implementation.
