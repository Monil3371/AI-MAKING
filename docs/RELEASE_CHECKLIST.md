# Release checklist

## Product and integration
- [ ] Product name is consistently shown as Chin Tap Dam Dam.
- [ ] Frontend and backend integration branches are reviewed and merged in dependency order.
- [ ] Every enabled screen has a tested API contract.
- [ ] Unsupported or planned features are not presented as available.

## Backend and data
- [ ] Full automated tests pass on the release commit.
- [ ] Alembic migrations apply cleanly to a fresh database.
- [ ] PostgreSQL behavior is tested.
- [ ] Document ownership and cross-user access tests pass.
- [ ] Persistent private document storage is configured.
- [ ] Backups and restoration are tested.
- [ ] Retention and account deletion behavior is documented and implemented.

## Security
- [ ] HTTPS and trusted CORS origins configured.
- [ ] Secrets are only in secret manager/environment variables.
- [ ] Rate limiting and request-size limits enabled.
- [ ] JWT expiry/rotation and password handling reviewed.
- [ ] Provider data handling and privacy disclosures reviewed.
- [ ] Security/dependency scan completed.

## AI, quotas and payments
- [ ] Live provider calls tested in staging.
- [ ] Provider spending limits and alerts configured.
- [ ] Credit costs and limits validated against actual provider costs.
- [ ] Concurrent usage and idempotency tests pass.
- [ ] Subscription checkout and signed webhook processing tested before paid plans are advertised.
- [ ] Failed, cancelled and refunded payments handled.

## Operations
- [ ] Monitoring, logs, error reporting and alerts configured.
- [ ] Deployment and rollback steps tested.
- [ ] Load and smoke tests completed.
- [ ] Support contact, terms and privacy policy published.
- [ ] Release notes and version tag prepared.
