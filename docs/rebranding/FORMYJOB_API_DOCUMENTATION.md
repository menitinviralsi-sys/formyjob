# FormyJob API Documentation

## Identity

- API title: `FormyJob API`.
- Description: `Backend API for the FormyJob work and business management platform.`
- Version: `0.1.0`.
- Prefix: `/api/v1`.

The API was previously displayed under the TUNTAS name. The branding change does not alter endpoint
paths or API behavior.

## Health

- `GET /api/v1/health/live`
- `GET /api/v1/health/ready`

The ready endpoint requires an available PostgreSQL session and executes `SELECT 1`.

## Authentication and Authorization

Protected operations require normal backend authentication and database-backed authorization.
JWT issuer and audience remain `TUNTAS` and `tuntas-api` during initial rebranding.

Backend authorization remains separate from:

- Android presentation visibility.
- Global account role.
- Workspace membership role.
- Organization position.
- Matter-level collaborator access.

## Implemented API Areas

The complete route inventory is defined by `backend/app/api/router.py` and OpenAPI generation.
Documentation must derive routes from source rather than maintain a separate duplicate contract.

Implemented source areas include:

- Authentication and refresh sessions.
- Workspaces and workspace membership.
- Account registration and invitations.
- Matters.
- Tasks.
- Follow-ups.
- Synchronization conflicts.
- Health checks.

## Contract Preservation

R03B does not change:

- HTTP methods.
- Route paths.
- Pydantic request schemas.
- Response schemas.
- Status codes.
- Error responses.
- Authentication dependencies.
- Authorization rules.

OpenAPI metadata may be generated from source to verify route and schema compatibility.
