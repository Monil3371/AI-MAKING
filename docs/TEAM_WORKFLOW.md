# Team workflow and ownership

## Ownership boundaries
- **Backend owner:** FastAPI routes, schemas, models, services, migrations, backend configuration, backend tests and backend API documentation.
- **Frontend owner:** frontend application, components, styling, client-side state and API integration in the frontend area.
- **Document AI / quality contributor:** document-processing utilities, extraction quality and related tests/docs as assigned.
- **Project owner:** product direction, final integration decisions, access, secrets, release approval and scope prioritization.

Update these assignments in this file when the team explicitly changes responsibilities. A contributor should not rewrite another person's area without coordination and review.

## Branch strategy
- `main`: stable integration branch.
- `feat/backend-*`: backend feature work.
- `frontend/*`: frontend work.
- `feat/document-ai-quality`: document AI/quality contribution.
- `docs/*`: documentation-only work.

The current backend work is organized as a stacked pull-request chain. Review each PR's base and head branch before merging; merge in dependency order, not all at once.

## Pull-request rules
1. Create a focused branch from the agreed base.
2. Keep commits limited to one coherent change.
3. Do not commit secrets, local databases, uploaded files or generated artifacts.
4. Add tests for behavior and update docs/API contracts.
5. Run the full relevant test suite and check CI.
6. Request review from the owner of any affected area.
7. Resolve conflicts deliberately; do not force-push over another contributor's work without agreement.
8. Merge only after explicit approval and successful required checks.

## Communication
For API changes, document endpoint, method, auth, request/response schema, errors and credit cost. Notify the frontend owner before changing a contract. Use issues for tasks and pull requests for reviewable changes.
