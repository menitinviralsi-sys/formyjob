# PHASE R02 — FormyJob Rebranding Migration Plan

Planning date: 2026-12-04

Status: READ-ONLY MIGRATION PLAN

This document is a migration plan based on the approved [Phase R01 audit report](./PHASE_R01_AUDIT_REPORT.md).
It does not authorize source implementation, file renaming, database changes, deployment changes,
secret changes, or provider configuration.

## 1. Approved Baseline

The initial rebranding baseline is:

| Area | Approved value |
|---|---|
| Product name | FormyJob |
| Primary domain | `formyjob.my.id` |
| Web application | `app.formyjob.my.id` |
| API | `api.formyjob.my.id` |
| Android application ID | `id.mfahmifauzy.formyjob` |
| Android namespace | `id.mfahmifauzy.formyjob` |
| Java package | `id.mfahmifauzy.formyjob` |
| Backend display name | `FormyJob API` |

The following remain unchanged during this migration:

- PostgreSQL schema and existing data.
- Room database schema and Room version.
- Existing PostgreSQL and Alembic migrations.
- `/api/v1` routes and request/response contracts.
- Workspace, matter, task, follow-up, sync, and invitation business logic.
- Authorization, organization roles, and SUPER_ADMIN behavior.
- Offline-first architecture and synchronization behavior.
- The legacy root `app/` project boundary.

The initial migration also preserves:

- JWT issuer: `TUNTAS`.
- JWT audience: `tuntas-api`.
- Existing TUNTAS environment variable names until a documented compatibility plan is complete.

## 2. Migration Principles

1. Rebranding must not change application behavior or data semantics.
2. Source changes must be separated from provider/dashboard changes.
3. PostgreSQL, Alembic, and Room database versions must not be changed for branding.
4. API routes and API schemas must not be changed for branding.
5. JWT issuer and audience must remain unchanged during initial rollout.
6. Existing environment variable names must remain usable unless a deprecation alias is delivered
   and verified.
7. Historical reports must not be deleted or rewritten as if the old brand never existed.
8. Generated build, `.venv`, cache, and report directories must not be treated as source.
9. Android package and application-ID changes require a separate installed-app migration decision.
10. Any dashboard or DNS change requires explicit owner execution and verification.

## 3. Dependency Map

```text
Approved brand assets
  -> Android launcher/app name
  -> Android resources/themes/package

Approved application ID/package
  -> Gradle namespace/applicationId
  -> Java source/test package tree
  -> Manifest activities/classes
  -> Room database package and schema export references
  -> Instrumentation and unit test package names

Approved domains
  -> DNS and TLS
  -> Android API base URL
  -> Web public URL/canonical metadata
  -> CORS and provider auth configuration
  -> Resend sender/domain
  -> API service configuration

Backend APP_NAME
  -> FastAPI title/OpenAPI
  -> Environment template
  -> Deployment documentation

Android build properties
  -> Debug and release API URL
  -> staging/release guard behavior
  -> Test scripts and local.properties

Room package rename
  -> Existing Java package imports
  -> Database class reference
  -> Existing database name policy
  -> Room schema export paths
  -> Migration test assets

PostgreSQL and JWT compatibility
  -> No schema migration
  -> Preserve issuer/audience
  -> Preserve existing refresh/token behavior
  -> Preserve existing database data and Alembic head
```

## 4. Exact Source File Inventory

### 4.1 Android identity and build

| File | Planned change category | Required R02/R03 treatment |
|---|---|---|
| `android/settings.gradle.kts` | Product build name | Change `TUNTAS` to `FormyJob` in implementation phase. |
| `android/app/build.gradle.kts` | Application identity and API properties | Update namespace/application ID; plan API property compatibility aliases. |
| `android/app/src/main/AndroidManifest.xml` | Application, theme and app name | Update `FormyJob` application class/theme references after package rename. |
| `android/app/src/main/res/values/strings.xml` | User-visible app name/tagline | Change app name to FormyJob and update approved tagline. |
| `android/app/src/main/res/values/themes.xml` | Theme/resource names | Rename TUNTAS/FormyJob resource names only if included in source rebranding. |
| `android/app/src/main/res/values-night/themes.xml` | Dark theme names | Match the new theme/resource names. |
| `android/app/src/main/res/values/styles.xml` | Internal style names | Rename brand-prefixed styles consistently. |
| `android/app/src/main/res/values/colors.xml` | Internal color names | Rename only if a FormyJob resource naming scheme is approved. |
| `android/app/src/main/res/xml/data_extraction_rules.xml` | Android preferences | Plan session preference migration before filename changes. |
| `android/app/src/main/res/mipmap-*` | Launcher assets | Replace with approved FormyJob launcher assets. |
| `android/app/src/main/res/drawable/ic_launcher_*` | Adaptive icon vectors | Replace with approved FormyJob artwork as required. |

### 4.2 Android Java source and tests

The source package root changes from:

`id/mfahmifauzy/tuntas`

to:

`id/mfahmifauzy/formyjob`

Implementation should rename the package tree and update imports in:

- `android/app/src/main/java/`
- `android/app/src/test/java/`
- `android/app/src/androidTest/java/`
- `android/app/src/syncRuntimeHarness/java/`

Brand-prefixed Java classes that require planning and coordinated rename include:

- `TuntasApplication`
- `TuntasDatabase`
- `TuntasApi`
- `TuntasApiClient`
- `TuntasMatterRoomMigrationTest`
- `TuntasRoomInstrumentedTest`
- `TuntasSyncOutboxMigrationTest`
- `TuntasTaskFollowUpRoomMigrationTest`
- `TuntasWorkspacePositionMigrationTest`
- `TuntasApiNetworkTest`

No business DTO, endpoint, database entity, or synchronization class name change should alter its
fields or behavior.

### 4.3 Android Room migration assets

| File | Planned treatment |
|---|---|
| `android/app/src/main/java/id/mfahmifauzy/tuntas/data/local/TuntasDatabase.java` | Rename Java class/package only in implementation; preserve database name, version 7, migration objects 1-7, and entities. |
| `android/app/schemas/id.mfahmifauzy.tuntas.data.local.TuntasDatabase/1.json` through `7.json` | Preserve versions and history. Update export paths/class identity only in a package migration step. |
| `android/app/src/androidTest/assets/id.mfahmifauzy.tuntas.data.local.TuntasDatabase/1.json` | `2.json` | Preserve migration test input and update paths consistently. |
| `android/app/src/androidTest/java/.../Tuntas*RoomMigrationTest.java` | Rename test class/package; preserve migration assertions and version coverage. |
| Local Room database name `tuntas_local_cache` | Preserve for installed-app compatibility unless a separate local-state migration is approved. |

No Room destructive fallback migration may be introduced.

### 4.4 Android API and build properties

Planned compatibility policy:

- Introduce `FORMYJOB_API_BASE_URL` after approval.
- Introduce `FORMYJOB_PRODUCTION_API_BASE_URL` after approval.
- Introduce `formyJobStagingBuild` after approval.
- Continue reading existing `TUNTAS_API_BASE_URL`,
  `TUNTAS_PRODUCTION_API_BASE_URL`, and `tuntasStagingBuild` only as compatibility aliases.
- Preserve HTTPS/release and staging-domain validation.
- Point staging debug builds to `https://api.formyjob.my.id/api/v1/`.
- Point release builds only after the approved API and TLS setup is verified.

The existing aliases must not be silently removed because local properties and scripts may depend
on them.

### 4.5 Backend source

| File | Planned change |
|---|---|
| `backend/app/core/config.py` | Set only `app_name` default to `FormyJob API` for initial branding; preserve JWT issuer/audience and all existing variable names. |
| `backend/.env.example` | Update display-name example while preserving TUNTAS environment key compatibility. |
| `backend/.env.staging.example` | Set `APP_NAME=FormyJob API`; preserve approved JWT and database configuration shape. |
| `backend/app/services/email.py` | Update user-visible sender subjects/message copy to FormyJob when implementation is approved. |
| `backend/app/services/authentication.py` | No role, authorization or login logic change; preserve JWT values. |
| `backend/app/management/bootstrap_super_admin.py` | No behavior change; plan new environment names only with old-name compatibility. |
| `backend/pyproject.toml` | Plan package/distribution name `formyjob-backend`; preserve runtime package `app`. |
| `backend/app/__init__.py` | Update brand docstrings only. |
| `backend/app/api/__init__.py` | Update brand docstring only. |
| `backend/app/management/__init__.py` | Update brand docstring only. |

Backend package `app` must remain unchanged to preserve Render's `app.main:app` start command,
imports, migrations, and API startup.

### 4.6 Public web assets

Implementation should update:

- `website/index.html`
- `website/assets/favicon.svg`
- `website/assets/og-image.png`
- `website/assets/css/styles.css` comments
- `website/assets/js/main.js` comments
- `website/README.md`

The publishing release mirror is also affected:

- `github-pages-release/index.html`
- `github-pages-release/assets/favicon.svg`
- `github-pages-release/assets/og-image.png`
- `github-pages-release/assets/css/styles.css`
- `github-pages-release/assets/js/main.js`
- `github-pages-release/PUBLISH_TO_GITHUB.md`

Canonical, Open Graph and Twitter URLs must eventually use the approved FormyJob web domain.
The public static site must continue to receive no secrets or provider credentials.

### 4.7 Documentation

Core source documentation that will be updated in implementation:

- `README.md`
- `AGENTS.md`
- `.github/copilot-instructions.md`
- `docs/PRODUCT_SPECIFICATION.md`
- `docs/ARCHITECTURE.md`
- `docs/DATABASE_DESIGN.md`
- `docs/API_CONTRACT.md`
- `docs/UI_UX_GUIDELINES.md`
- `docs/SECURITY_GUIDELINES.md`
- `docs/SYNC_STRATEGY.md`
- `docs/IMPLEMENTATION_STATUS.md`
- `docs/DEVELOPMENT_ROADMAP.md`
- `docs/DECISION_LOG.md`
- `docs/deployment/ENVIRONMENT_VARIABLES.md`
- `docs/deployment/DEPLOYMENT_RUNBOOK.md`
- `docs/deployment/DEPLOYMENT_READINESS.md`
- `backend/README.md`

Historical reports and filenames containing TUNTAS must remain intact unless separately approved
for archival/rename. They must not be edited to falsify prior implementation history.

### 4.8 Scripts, workflows and tests

Planned inventory:

- `scripts/backup/backup-supabase.sh`
- `scripts/backup/README.md`
- `.github/workflows/database-backup.yml`
- `.github/workflows/database-restore-test.yml`
- Backend unit and integration tests that assert TUNTAS display names or sender subjects.
- Android unit and instrumentation tests that assert package identity.
- Local Gradle scripts and test harness names that contain TUNTAS.

Provider-neutral secret names such as `SUPABASE_BACKUP_DATABASE_URL`, `SUPABASE_CA_CERT`,
`AGE_PUBLIC_KEY`, `AGE_IDENTITY`, `BACKUP_RELEASE_TAG`, and `RETENTION_BACKUPS` should remain
unless there is a separate approved secret migration.

## 5. Migration Order

### R03 — Source identity and documentation preparation

1. Freeze the approved brand asset package.
2. Inventory working-tree changes and generated artifacts.
3. Establish baseline test evidence for backend, Android, and website.
4. Update backend `APP_NAME` only.
5. Add environment-variable compatibility aliases without removing old names.
6. Update public sender/display copy only after domain approval.
7. Update canonical documentation and public website source.
8. Add tests for display name and compatibility behavior.
9. Commit source and documentation as a reviewed rebranding release.

### R04 — Android package migration

1. Create a package-rename branch or isolated implementation commit.
2. Rename the Java package tree to `id.mfahmifauzy.formyjob`.
3. Update namespace and application ID in Gradle.
4. Update manifest application/class/theme references.
5. Rename FormyJob-prefixed Java classes and imports.
6. Preserve the existing Room database name and Room version 7.
7. Preserve migration 1-7 and schema export history.
8. Update Android API Gradle properties and compatibility aliases.
9. Replace launcher resources and app name.
10. Update unit, instrumented, migration, and package configuration tests.
11. Build debug and release validation artifacts.
12. Verify installation behavior and existing-user upgrade strategy before distribution.

### R05 — Provider/dashboard migration

No database migration is needed.

1. Configure DNS for `formyjob.my.id`, `app.formyjob.my.id`, and `api.formyjob.my.id`.
2. Obtain TLS for the web and API domains.
3. Configure web hosting for `app.formyjob.my.id`.
4. Configure Render custom API domain and HTTPS.
5. Configure provider CORS/redirect settings only when the web app and authentication flows are
   verified.
6. Configure a verified Resend sender/domain.
7. Update Render display name and public deployment metadata.
8. Preserve the current JWT issuer and audience.
9. Preserve Supabase project identity and data.
10. Preserve the existing database credentials and backup workflow unless the owner separately
    approves rotation.

## 6. Build and Deployment Dependencies

| Dependency | Required state before implementation |
|---|---|
| FormyJob brand assets | Approved logo, favicon, social image and launcher icon |
| Android application ID decision | Approved `id.mfahmifauzy.formyjob` |
| Existing-app migration decision | Choose new standalone app versus in-place package compatibility |
| Domain ownership | DNS control for `formyjob.my.id` |
| Web hosting | Target for `app.formyjob.my.id` |
| API custom domain | Render support and DNS records for `api.formyjob.my.id` |
| TLS certificate | Issued for web/API domains |
| Resend domain | Verification and approved sender identity |
| Render environment | `APP_NAME=FormyJob API` only after source compatibility is verified |
| Supabase | Existing database/project retained; no data or schema action |
| JWT | Existing issuer/audience preserved |
| Repository source | Correct remote source tree and push/branch access |

## 7. Database and Authentication Risks

### PostgreSQL

Risk: Low for branding when no schema mutation is performed.

Required control:

- No rebranding migration may add, rename or drop tables/columns.
- Alembic head remains unchanged unless an unrelated approved feature requires it.
- Existing backup and restore gates remain mandatory before any remote change.

### Room

Risk: High.

- `applicationId`/package rename can affect installed application identity.
- Existing local cache must remain on the existing data path or be migrated explicitly.
- Room version must remain 7.
- Existing migrations 1-7 must remain intact.
- No destructive fallback migration or automatic database recreation is allowed.
- The existing preference filename should remain unchanged until a compatibility migration exists.

### JWT

Risk: Medium.

- Preserve `TUNTAS` issuer and `tuntas-api` audience.
- Do not regenerate or reissue tokens solely for branding.
- Changing issuer/audience in the initial phase would invalidate or reject existing tokens.

### SUPER_ADMIN and authorization

Risk: Critical if inadvertently changed.

- Rebranding must not alter global role, organization position, workspace membership or grants.
- Tests must confirm SUPER_ADMIN behavior remains unchanged.
- No auto-promotion or credential provisioning is allowed.

### Environment compatibility

Risk: Medium/High.

- TUNTAS-prefixed Gradle and backend variables may be used by CI or local devices.
- A compatibility alias is required before removing old names.
- `TUNTAS_BOOTSTRAP_SUPER_ADMIN_*` must remain available or have an explicit new-name migration.
- The test-only `TUNTAS_TEST_DATABASE_URL` can remain unchanged in R02 to preserve test isolation.

## 8. Rollback Procedures

### Source rollback

- Revert only the rebranding commit(s); do not reset or force-push unrelated repository history.
- Restore old package/resources while preserving new brand assets outside source until final decision.
- Keep JWT issuer/audience and environment compatibility values unchanged.
- Rebuild and reinstall the previously approved APK.

### Android rollback

- If the application ID was not changed, restore source/package resources and rebuild.
- If a separate FormyJob application ID was published, keep the old TUNTAS APK available and do not
  attempt to downgrade installed data.
- Preserve the Room database name and version.
- Do not change migrations or delete user cache to restore the UI.
- Restore old API base URL build properties if the new domain is unavailable.

### Web rollback

- Re-publish the previous static web release.
- Restore old canonical URLs and social metadata if the FormyJob domain is not healthy.
- Remove or deactivate DNS records only through the owner-approved provider process.
- Do not expose backend credentials through a fallback page.

### API rollback

- Redeploy the previous backend revision.
- Keep database and JWT configuration unchanged.
- Restore the old public API host only if no data or schema change occurred.
- Do not run Alembic downgrade for rebranding rollback.

### Provider rollback

- Keep existing Supabase project, database credentials, backup assets and Resend configuration.
- Roll back DNS only if the domain is proven unhealthy.
- Revert Render environment display names, not secrets, through provider dashboard controls.

## 9. Validation and Regression Strategy

### Source baseline

- Record repository status and remote commit before R03.
- Verify no secret or generated artifact is added.
- Verify the legacy root `app/` project remains untouched.

### Backend

Required tests:

- Settings test for `APP_NAME=FormyJob API`.
- Default JWT issuer/audience remain `TUNTAS` and `tuntas-api`.
- TUNTAS environment-name compatibility remains operational.
- HTTPS and staging startup validation remain intact.
- Unit suite: `pytest tests/unit -ra`.
- Full isolated PostgreSQL suite: `pytest -ra`.
- Alembic source head remains `c3e4f5a6b7c8`.
- Alembic current/head comparison remains unchanged on test database.
- Email sender tests preserve OTP purpose separation and verify updated branding copy.
- SUPER_ADMIN bootstrap and authorization tests.

### Android

Required tests:

- Package configuration test validates `id.mfahmifauzy.formyjob`.
- Manifest, namespace and application label tests.
- JVM suite: `gradlew.bat testDebugUnitTest --rerun-tasks --no-daemon`.
- Room migration tests for versions 1-7.
- Existing Room 7 cache and sync outbox tests.
- Offline sync and conflict resolution tests.
- Login, refresh, logout, workspace and registration tests.
- Cleartext traffic and API staging/release URL tests.
- Instrumented test on a controlled device after package migration.

### Web

- Desktop/mobile visual verification.
- Lighthouse/Playwright/a11y checks if available.
- Verify FormyJob title, description, favicon, Open Graph, and Twitter metadata.
- Verify no secret or backend URL is exposed.
- Verify canonical URL and asset paths under `app.formyjob.my.id`.

### Domain and deployment

- DNS records resolve correctly.
- TLS is valid for `app.formyjob.my.id` and `api.formyjob.my.id`.
- Android reaches `api.formyjob.my.id` over HTTPS.
- Public web application is reachable over HTTPS.
- API `/api/v1/health/live` and `/api/v1/health/ready` return expected results.
- Existing JWT issuer/audience remain accepted.
- Existing accounts and SUPER_ADMIN authorization remain operational.
- Existing PostgreSQL data and schema remain unchanged.

## 10. Source Versus Dashboard Configuration

### Source changes

- Java package and application namespace.
- Android application ID and resources.
- Gradle project name and build properties.
- Backend display name and email copy.
- Public static website copy/assets.
- Documentation and test names.
- Optional backup asset labels.

### Owner/provider dashboard changes

- `formyjob.my.id` DNS.
- Web application hosting and TLS.
- Render custom domain and TLS.
- Render service display name.
- Supabase project display name or authentication URL settings.
- Resend sender domain and domain-verifying DNS records.
- GitHub repository rename or custom domain settings.
- Android app listing/signing identity after application-ID decision.
- API key/secret values, if separately rotated.

The implementation agent must not execute provider-dashboard changes from R02.

## 11. Items Requiring Owner Approval

1. Final Android application-ID migration strategy.
2. Existing-user upgrade and standalone-app distribution policy.
3. Final FormyJob logo, launcher icon, favicon and social image.
4. Approved public tagline and Indonesian/English copy.
5. DNS ownership and issuance for `formyjob.my.id`.
6. Web hosting deployment for `app.formyjob.my.id`.
7. Custom Render domain for `api.formyjob.my.id`.
8. Supabase dashboard display-name/auth URL changes.
9. Resend verified sender domain and sender display name.
10. GitHub repository rename/redirect.
11. Environment-variable alias names and compatibility removal date.
12. Local Room database name migration decision.
13. Any package or brand change affecting Play/App Store listing.

No owner action in this list is assumed complete.

## 12. Implementation Scope Estimate

| Phase | Scope | Relative effort | External gate |
|---|---|---:|---|
| R03A — Baseline and backend display | Settings, templates, docs, sender copy, compatibility tests | Low | Brand copy and domain approval |
| R03B — Public web | HTML, metadata, assets and static mirror | Low-Medium | Final brand assets |
| R03C — Documentation | Canonical and deployment docs | Medium | Source inventory review |
| R04A — Android package tree | 113 main/test source files and imports | High | Application-ID/Room strategy |
| R04B — Android resources/build | Gradle, manifest, themes, colors, launcher | Medium | Approved assets |
| R04C — Android tests and room | Migration assets, JVM and device tests | High | Controlled device |
| R05A — DNS/TLS/web | Three domain names and hosting | Medium | Domain owner |
| R05B — API custom domain | Render DNS/TLS/service configuration | Medium | Render owner |
| R05C — Provider identity | Resend/Supabase/GitHub display setup | Medium | Provider credentials |

Historical report updates are documentation-only and should not be bundled with database or API
implementation.

## 13. R03/R04 Readiness Verdict

### Readiness for R03

**NOT READY FOR IMPLEMENTATION**

R03 can begin only after the brand assets, package/application-ID strategy, domain ownership, and
environment compatibility policy are approved. Documentation-only display changes can be prepared,
but this plan does not approve implementation.

### Readiness for R04

**BLOCKED**

R04 requires:

- Final application-ID migration decision.
- Final Java package strategy.
- Final Room database compatibility decision.
- Local preference/session compatibility decision.
- Approved launcher assets.
- Baseline Android test evidence.

### Readiness for R05

**BLOCKED**

R05 requires owner-controlled DNS, hosting, provider credentials, TLS, and Resend configuration.
Database migration and provider secret rotation are not required for rebranding and must not be
bundled into R03/R04.
