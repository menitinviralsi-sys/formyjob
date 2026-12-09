# PHASE R02.1 — Corrected FormyJob Rebranding Migration Plan

Planning date: 2026-12-04

Status: READ-ONLY CORRECTED PLAN

This corrected plan supersedes ambiguous migration statements in [Phase R02](./PHASE_R02_MIGRATION_PLAN.md)
and is based on the approved [Phase R01 audit report](./PHASE_R01_AUDIT_REPORT.md).

This document does not authorize source implementation, file renaming, database changes,
deployment changes, DNS changes, provider configuration, or provider credential changes.

## 1. Approved Baseline

| Area | Approved value |
|---|---|
| Product | FormyJob |
| Primary domain | `formyjob.my.id` |
| Web application | `app.formyjob.my.id` |
| API | `api.formyjob.my.id` |
| Android application ID | `id.mfahmifauzy.formyjob` |
| Android namespace | `id.mfahmifauzy.formyjob` |
| Java package | `id.mfahmifauzy.formyjob` |
| Backend display name | `FormyJob API` |

The corrected plan also preserves:

- PostgreSQL schema and existing data.
- Existing Alembic migrations and Alembic revision history.
- Room database version 7 and migrations 1-7.
- Room database name `tuntas_local_cache`.
- All existing Room entities and data rules.
- `/api/v1` API routes and contracts.
- JWT issuer `TUNTAS`.
- JWT audience `tuntas-api`.
- Personal Workspace, Team Workspace, role and SUPER_ADMIN behavior.
- Offline-first, synchronization, conflict, and outbox behavior.
- Existing provider credentials and secret boundaries.
- The legacy root `app/` project and its current boundary.
- Historical reports and evidence.

## 2. Android Identity Correction

Android identity contains three separate values that must not be conflated:

| Identity | Current value | Approved value | Function |
|---|---|---|---|
| Application ID | `id.mfahmifauzy.tuntas` | `id.mfahmifauzy.formyjob` | Android install and Play/signing identity |
| Namespace | `id.mfahmifauzy.tuntas` | `id.mfahmifauzy.formyjob` | Android Gradle generated-code and R/BuildConfig namespace |
| Java package | `id.mfahmifauzy.tuntas` | `id.mfahmifauzy.formyjob` | Java/Kotlin source package and import identity |

The approved application ID strategy is to publish FormyJob as:

`id.mfahmifauzy.formyjob`

This is a confirmed separate Android application identity. Android does not treat a package rename
as an in-place update from `id.mfahmifauzy.tuntas`.

Consequences:

- The TUNTAS and FormyJob applications can coexist as separate installed apps.
- Existing TUNTAS private app data will **not** automatically transfer to FormyJob.
- Private account sessions, cached Room data, token vault entries, sync outbox state, conflict
  state, and preferences remain owned by the TUNTAS installation unless an explicit migration
  feature is designed and approved.
- A package rename does not create server-side data loss: PostgreSQL remains shared by account and
  API identity, not by Android application ID.
- No automatic server-side account transfer is implied by the Android package change.

### Clean-install policy

The initial FormyJob package may be validated through a clean installation:

1. Keep the TUNTAS APK as a separate old-version artifact.
2. Install the FormyJob APK with `id.mfahmifauzy.formyjob`.
3. Do not reuse TUNTAS private app data as proof of in-app migration.
4. Authenticate normally through the backend.
5. Recreate or resynchronize cache data through approved API flows.
6. Do not clear TUNTAS app data during FormyJob testing.

Clean-install testing must not infer that private cache migration occurred.

### Rollback policy

If the FormyJob package fails validation:

- Keep the old TUNTAS APK and old source/release revision available.
- Do not publish the new application ID as an in-place TUNTAS update.
- Reinstall or continue using the old TUNTAS package only if data and sessions remain intact.
- Do not delete TUNTAS app data as rollback.
- Do not transfer or delete server data to reverse an APK problem.
- Restore source and build configuration through a reviewed commit revert.

## 3. Room Database Correction

The Room database policy is unchanged by the Java package or application-ID migration:

- Database class: `TuntasDatabase` may be renamed only as source branding.
- Java package may become `id.mfahmifauzy.formyjob`.
- Room database name remains `tuntas_local_cache`.
- Room database version remains `7`.
- Migrations 1-7 remain required and must not be merged or renumbered.
- All existing entities remain unchanged.
- All existing data rules remain unchanged.
- No destructive migration fallback is allowed.
- No fallback `fallbackToDestructiveMigration()` behavior may be enabled.
- No local database file, cache, sync outbox, conflict, token, or preference may be deleted as
  part of rebranding.

### Preserved migrations

The following migration history is mandatory:

- `MIGRATION_1_2`
- `MIGRATION_2_3`
- `MIGRATION_3_4`
- `MIGRATION_4_5`
- `MIGRATION_5_6`
- `MIGRATION_6_7`

No Room migration step may be removed or rewritten to hide package, class, or branding changes.

### Schema export history

The repository contains historical Room schema exports under:

`android/app/schemas/id.mfahmifauzy.tuntas.data.local.TuntasDatabase/`

This history must be preserved:

- Versions 1-7 remain evidence of the existing Room schema history.
- Historical migration evidence must not be deleted or rewritten.
- Package/class renaming must not alter entity schemas or database version.
- A future implementation may generate a new export path using the FormyJob package/class
  identity, but it must not treat that as a replacement for old historical evidence.
- Historical and future schema directories must be retained and distinguished clearly.
- Migration test assets named with the old package remain valid historical fixtures and must not
  be silently rewritten.

Any implementation decision to copy or duplicate the final schema export must preserve the exact
Room 1-7 database structure and explicitly document the package-path-only change.

## 4. Domain and DNS Correction

Approved domains:

| Purpose | Domain |
|---|---|
| Primary domain | `formyjob.my.id` |
| Web application | `app.formyjob.my.id` |
| API | `api.formyjob.my.id` |

The `app` and `api` names are subdomains of `formyjob.my.id`. They do not require separate
registrations or separate purchases of a root domain.

Three separate concerns must be managed independently:

### DNS

- The owner must add and verify DNS records for `app.formyjob.my.id`.
- The owner must add and verify DNS records for `api.formyjob.my.id`.
- DNS configuration remains provider-owned and is not complete until resolution is verified.
- DNS alone does not mean a website or API is deployed.

### Hosting

- `app.formyjob.my.id` requires a web hosting target, such as static Pages hosting or another
  explicitly approved host.
- `api.formyjob.my.id` requires an API hosting target, such as the approved Render service.
- Hosting configuration must bind the correct service to the subdomain.
- Hosting must not be assumed complete merely because DNS exists.

### TLS

- `app.formyjob.my.id` requires valid HTTPS certificate issuance and renewal.
- `api.formyjob.my.id` requires valid HTTPS certificate issuance and renewal.
- Android release/staging builds must use HTTPS and the approved hostname.
- No provider certificate, DNS, hosting or custom-domain configuration is assumed to be complete
  by this repository audit.

The repository may store domain names in source and documentation, but provider credentials, DNS
records and certificates remain outside source control.

## 5. Migration Phase Separation

The migration is divided into independent phases.

### 5.1 Brand identity and assets

Scope:

- Final logo and wordmark.
- Android launcher icon.
- Favicon.
- Open Graph image.
- Brand colors and approved product tagline.

Dependencies:

- Owner approval of the FormyJob brand package.
- Final Android app/listing identity decision.

No application behavior or database code is included.

### 5.2 Documentation

Scope:

- README and canonical specifications.
- Deployment and environment documentation.
- Copilot instructions and migration reports.
- Development roadmap and implementation status.

Rules:

- Do not rewrite historical reports.
- Preserve old brand evidence as archival history.
- Add superseding decisions only in new dated documents or the decision log.

### 5.3 Backend branding

Scope:

- FastAPI `APP_NAME=FormyJob API`.
- Email subject, sender display and user-visible copy.
- Backend package metadata and brand-only docstrings.

Rules:

- Preserve backend package name `app`.
- Preserve Render start command and `/api/v1` routing.
- Preserve JWT issuer and audience.
- Preserve TUNTAS environment variable compatibility.
- Do not rotate provider credentials or database credentials.

### 5.4 Website branding

Scope:

- Public HTML, metadata, favicon and social image.
- Canonical URLs for `app.formyjob.my.id`.
- Public CSS/JS comments and brand copy.
- Publishing mirror synchronization.

Rules:

- No backend secret or database credential may enter the site.
- No CORS or API contract change is a branding requirement.
- Static deployment is separate from DNS and TLS configuration.

### 5.5 Android package migration

Scope:

- Application ID and namespace.
- Java package tree and imports.
- Manifest, resources and launcher assets.
- Class names and test/package identities.
- Gradle API base URL properties.
- Room schema export path handling.

Rules:

- Room version and migrations remain 7 and 1-7.
- Room database name remains `tuntas_local_cache`.
- No destructive Room migration.
- No private data transfer is assumed.
- Package migration produces a separate installation.
- Existing TUNTAS and FormyJob APKs must remain separately identifiable.

### 5.6 Domain and deployment

Scope:

- Root-domain DNS ownership.
- App/API subdomain DNS records.
- Web and API hosting targets.
- TLS certificates.
- Render custom domain.
- Resend sender domain.
- Provider display names.

Rules:

- This is owner/provider activity, not source implementation.
- PostgreSQL data and schema are not migrated for this phase.
- Existing credentials are retained unless separately approved and rotated.

### 5.7 Regression testing

Scope:

- Backend unit/full PostgreSQL suites.
- Android JVM/instrumented/Room tests.
- Web metadata and responsive/accessibility tests.
- Domain, TLS and API smoke tests.
- Clean-install and rollback tests.

No migration phase is complete merely from source compilation. Each result must have executable
test evidence and a captured artifact.

## 6. Dependencies

### R03 dependencies

R03 source work depends on:

- Approved FormyJob copy.
- Approved app name and product assets.
- Approval to change only display branding before domain provider setup.
- Environment compatibility plan for old TUNTAS keys.
- Baseline backend and Android test evidence.

### R04 dependencies

R04 Android implementation depends on:

- Approved application ID `id.mfahmifauzy.formyjob`.
- Approved namespace and Java package.
- Clean-install/no-transfer policy accepted.
- Room version 7 and migrations 1-7 preserved.
- Schema export handling plan approved.
- Controlled Android test device.
- Final API hostname not required before source package work, but required before release testing.

### R05 dependencies

R05 domain/deployment depends on:

- Owner control of `formyjob.my.id`.
- DNS provider access.
- Web hosting provider access.
- Render custom-domain/TLS support.
- Resend domain/DNS access.
- Existing provider credential boundary.
- Completed backup and deployment gates unrelated to branding.

## 7. Database and Authentication Risk Register

| Risk | Severity | Control |
|---|---:|---|
| Room private data loss | Critical | Preserve database name/version/migrations; no destructive fallback; clean-install policy |
| Application package confusion | High | Separate application ID and APK artifacts; retain TUNTAS as old product |
| Schema export mismatch | Medium | Preserve historical exports and add/package updated exports without rewriting history |
| PostgreSQL accidental mutation | Critical | No rebranding Alembic migration or manual schema change |
| JWT issuer/audience change | High | Preserve `TUNTAS` and `tuntas-api` in initial rollout |
| Existing session invalidation | High | Do not rotate JWT keys or change issuer/audience |
| SUPER_ADMIN behavior change | Critical | No role, bootstrap or authorization logic changes |
| Workspace/sync behavior change | Critical | No route, table, entity or synchronization code change |
| Old environment key removal | High | Compatibility aliases and documented deprecation period |
| Domain certificate failure | Medium | TLS smoke tests and separate DNS/hosting/TLS verification |
| Provider credential exposure | Critical | Keep secrets in provider dashboards and existing secret boundaries |
| API contract drift | High | Contract snapshot and Android/backend mapping tests |

## 8. Exact Preserved and Migration-Affected Items

### Never migrate or rename

- PostgreSQL table names and columns.
- Alembic migration revision identities.
- `/api/v1` routes.
- JWT issuer and audience.
- SUPER_ADMIN provisioning behavior.
- Personal/Team Workspace authorization.
- Room database name `tuntas_local_cache`.
- Room version `7`.
- Room migrations 1-7.
- Existing provider secret names and credential values.
- Legacy root `app/` project boundary.
- Historical TUNTAS reports.

### Migration-affected source items

- Android application ID, namespace and Java package.
- Android app name and resources.
- Android TUNTAS-prefixed class names.
- Android Gradle API properties and compatibility aliases.
- Public landing page identity and assets.
- Backend `APP_NAME`.
- Email subject/sender display copy.
- Project and deployment documentation.
- New brand asset filenames and APK names.

### Provider-configured items

- DNS records.
- Web hosting.
- API custom domain.
- TLS certificates.
- Render display environment.
- Resend sender identity.
- Supabase display configuration.
- GitHub repository or Pages domain when separately approved.

## 9. Rollback and Recovery

### Source rollback

- Revert only the implementation commit(s) for the rebranding work.
- Preserve old source/build reports and do not rewrite historical evidence.
- Keep JWT, database and API configuration unchanged.
- Rebuild the old TUNTAS source revision if needed.

### Android rollback

- Keep the TUNTAS APK and FormyJob APK separate.
- Do not install the FormyJob APK over the TUNTAS package.
- Do not clear TUNTAS private data.
- Do not delete `tuntas_local_cache`.
- Do not change Room version or migrations during rollback.
- If a local issue occurs, restore the old APK/source and test against the old package identity.
- Server logout or data deletion is not a rollback mechanism.

### Backend rollback

- Redeploy the previous backend revision.
- Preserve database credentials and no remote migration.
- Restore only display-name configuration if necessary.
- Keep JWT issuer/audience unchanged.
- Do not run Alembic downgrade for branding rollback.

### Web rollback

- Republish the previous static release.
- Preserve the existing public host until the FormyJob host is verified.
- Roll back canonical/social metadata only through source or hosting restore.
- Do not expose credentials in a fallback page.

### DNS/hosting/TLS rollback

- Keep the existing API/web endpoints until new endpoints pass validation.
- Remove or change DNS records only with owner/provider access.
- Do not delete the current hosting or TLS target until FormyJob hosting is live.

## 10. Validation and Regression Tests

### Backend

- `APP_NAME` renders as `FormyJob API`.
- JWT issuer remains `TUNTAS`.
- JWT audience remains `tuntas-api`.
- Old TUNTAS environment names remain accepted during compatibility period.
- `/api/v1/health/live` remains database-independent.
- `/api/v1/health/ready` executes `SELECT 1`.
- Alembic source head remains `c3e4f5a6b7c8`.
- No PostgreSQL schema or data change occurs.
- Unit suite passes.
- Isolated PostgreSQL integration suite passes.
- SUPER_ADMIN and workspace authorization tests pass.
- Email purpose separation and brand copy tests pass.

### Android

- `applicationId` is `id.mfahmifauzy.formyjob`.
- `namespace` is `id.mfahmifauzy.formyjob`.
- Java package is `id.mfahmifauzy.formyjob`.
- TUNTAS and FormyJob APK packages are distinct.
- Clean installation succeeds.
- Existing TUNTAS private data is not cleared or assumed transferred.
- Room version remains 7.
- Migrations 1-7 pass.
- Room entities and sync outbox data rules pass.
- Schema export version 7 is valid.
- Historical schema exports remain present.
- JVM and instrumented suites pass.
- Offline, conflict, login, refresh, logout and workspace flows pass.
- Cleartext policy and HTTPS API restrictions pass.

### Web

- FormyJob title, metadata and brand assets are visible.
- Favicon and social image load from the approved hosting target.
- Canonical URLs point to `app.formyjob.my.id`.
- No secret or provider credential is present in source or output.
- Responsive, no-JS and accessibility behavior remain valid.

### Domain/deployment

- DNS resolution is verified independently for both subdomains.
- TLS certificates are valid for app and API subdomains.
- `app.formyjob.my.id` serves the public web application.
- `api.formyjob.my.id` serves the backend and health endpoints.
- Existing JWT and database accounts remain operational.
- Existing PostgreSQL data remains unchanged.

## 11. Migration Scope by Phase

| Phase | Scope | Readiness | External gate |
|---|---|---|---|
| R03A | Brand assets and copy approval | Ready after asset approval | Final logo, icon and copy |
| R03B | Backend display/documentation branding | Can begin independently | Display and copy approval |
| R03C | Public web branding | Can begin after final assets/domain copy | Final favicon/social image |
| R04 | Android applicationId/namespace/package/Room handling | Planned | Clean-install policy and controlled device |
| R05 | DNS, hosting, TLS and provider configuration | Planned | Owner/provider access |

## 12. Implementation Readiness Verdict

### Phase R03

**READY TO BEGIN for source-only brand/documentation preparation**, subject to final approval of
the FormyJob logo, launcher icon, favicon, social image and product copy.

R03 must exclude Android package migration and provider configuration. It may begin only as a
controlled source/documentation phase.

### Phase R04

**READY ONLY AFTER R03 source identity is stable.**

The Android application ID, namespace and Java package decisions are approved, but package migration
must include clean-install testing, no private-data-transfer guarantees, and strict Room 1-7
compatibility.

### Phase R05

**BLOCKED until owner/provider action completes.**

DNS, hosting, TLS, Render custom domain and Resend sender configuration have not been verified.
Subdomain names do not establish provider configuration.

## 13. Final R02.1 Status

The corrected migration plan is complete and more restrictive than R02:

- Application ID, namespace and Java package are separate documented identities.
- Changing applicationId creates a separate Android installation.
- Existing TUNTAS private app data does not transfer automatically.
- Room remains at version 7 with migrations 1-7 and database name `tuntas_local_cache`.
- Historical schema and migration evidence is preserved.
- `formyjob.my.id`, `app.formyjob.my.id` and `api.formyjob.my.id` have separate DNS, hosting and
  TLS requirements.
- Brand, documentation, backend, web, Android and deployment work are separated.
- PostgreSQL, JWT, API, authorization, synchronization and provider credentials remain preserved.
