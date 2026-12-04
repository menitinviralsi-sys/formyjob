# TUNTAS — Permanent Development Rules

## Purpose

These rules govern all future implementation work for TUNTAS. They protect architectural decisions and prevent premature or inconsistent changes.

## Mandatory rules

1. Read the documentation in `docs/` before changing code.
2. Do not change approved architecture or technology decisions without explicit approval.
3. Do not remove completed features without documented approval.
4. Do not create fake implementations or non-functional buttons.
5. Do not use dummy data as if it were production data.
6. Keep UI, ViewModel, use case, repository, and data source layers separate on Android.
7. Keep backend router, schema, service, repository, and model responsibilities separate.
8. Make every database change through a migration.
9. Never modify database schemas manually outside migration tooling.
10. Never store secrets, tokens, passwords, or API keys in source code.
11. Give every API endpoint validation and error handling.
12. Implement loading, empty, success, and error states for features.
13. Design for offline and synchronization failures.
14. Do not claim a feature is complete without testing evidence.
15. Do not claim tests pass unless they were actually run.
16. Do not advance roadmap phases without approval.
17. Keep Android implementation compatible with Java and XML.
18. Preserve consistent names for tables, fields, endpoints, models, and documentation terms.
19. Document new technical decisions.
20. Report any deviation from the specification.

## Android

- Use Java and XML.
- Use `android/` as the canonical Android project and `android/app/` as the application module.
- Preserve the root `app/` legacy Kotlin/Compose project until explicitly approved for removal.
- Never combine the legacy project and canonical project into one Gradle project.
- Follow Material Design and MVVM.
- Keep Room as the UI-facing local source of truth.
- Communicate with the backend only through Retrofit and FastAPI.
- Use LiveData or an explicitly consistent Java-compatible observable mechanism.
- Store offline mutations in the sync outbox and use WorkManager for synchronization.

## Backend

- Use Python and FastAPI.
- Use SQLAlchemy 2.x and Alembic.
- Validate requests and responses with Pydantic.
- Validate role and permission decisions on the backend.
- Expose REST endpoints below `/api/v1`.

## Database

- Use PostgreSQL.
- Use UUID primary keys, UTC timestamps, foreign keys, indexes, migrations, and server-side constraints.
- Add soft deletion and revision/version synchronization only according to the approved design.

## Security

- Authenticate users; never bypass authentication for demonstration convenience.
- Provision a demo account through seed or provisioning mechanisms that keep credentials outside source code.
- Do not grant SUPER_ADMIN automatically.
- Validate authorization for every protected operation.

## Stop conditions

Stop and request approval if a task would:

- Advance beyond an approved roadmap phase,
- Change a mandatory technology,
- Remove an existing feature,
- Add application source or API functionality during foundation-only work,
- Integrate AdMob SDKs,
- Create real credentials or real admin accounts,
- Perform manual schema changes,
- Add dependencies not required for the approved phase.
