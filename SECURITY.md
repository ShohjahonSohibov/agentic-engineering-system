# Security policy

## Reporting

Do not open a public issue for a suspected credential, private identifier, or exploitable bypass.
Use GitHub private vulnerability reporting when enabled.

## Repository safety boundary

Never commit credentials, `.env` files, session transcripts, agent memory, shell snapshots,
browser state, private repository history, deployment coordinates, customer data, or production
evidence. Examples must use reserved domains, documentation IP ranges, and fictional identifiers.

Every release must pass the public-content audit and secret scan. If sensitive material enters Git
history, stop publication, rotate affected credentials, and rebuild from a clean repository. Do not
assume deleting the latest file removes it from history.
