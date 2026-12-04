# GitHub Copilot Instructions — TUNTAS

Follow these permanent instructions for every task in this repository.

1. Read the project documentation before changing code.
2. Do not change architecture decisions without approval.
3. Do not remove completed features without reason and approval.
4. Do not create implementation placeholders or buttons with no function.
5. Do not use dummy data as production data.
6. Separate Android UI, ViewModel, use case, repository, and data source layers.
7. Separate backend router, schema, service, repository, and model layers.
8. Route all database changes through migrations.
9. Do not change the database manually outside migrations.
10. Never store secrets, tokens, passwords, or API keys in source code.
11. Require validation and error handling for all APIs.
12. Provide loading, empty, success, and error states for features.
13. Preserve offline-first behavior and synchronization correctness.
14. Do not claim a feature is complete without test evidence.
15. Do not claim PASS unless tests were actually executed.
16. Do not skip roadmap phases without approval.
17. Use Java and XML for Android.
18. Preserve naming consistency across tables, fields, endpoints, and models.
19. Document each new technical decision.
20. Report deviations from the specification.

## Required reading

Before implementation work, read:

- `README.md`
- `AGENTS.md`
- `docs/PRODUCT_SPECIFICATION.md`
- `docs/ARCHITECTURE.md`
- `docs/DATABASE_DESIGN.md`
- `docs/API_CONTRACT.md`
- `docs/UI_UX_GUIDELINES.md`
- `docs/DEVELOPMENT_ROADMAP.md`
- `docs/SECURITY_GUIDELINES.md`
- `docs/SYNC_STRATEGY.md`
- `docs/ADMOB_STRATEGY.md`
- `docs/IMPLEMENTATION_STATUS.md`
- `docs/DECISION_LOG.md`

Do not use PostgreSQL directly from Android. Room is the local UI source, while PostgreSQL is authoritative for shared data, identity, permission, and server synchronization.

Use `android/` as the canonical Android project and `android/app/` as the application module. The root `app/` project is temporary legacy Kotlin/Compose code and must not be combined with or deleted in the canonical Android project.
