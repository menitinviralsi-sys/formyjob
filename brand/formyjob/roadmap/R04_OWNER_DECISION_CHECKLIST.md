# R04 — Owner Decision Checklist

| Field | Value |
|---|---|
| Project | FormyJob |
| Phase | **R04 — Android Identity Readiness** |
| Document type | Owner decision checklist — M-10 recorded, R04 implementation blocked |
| Prepared date | 2026-12-08 |
| Current M-10 status | **APPROVED — Option A** |
| R04 implementation | **NOT AUTHORIZED / NOT STARTED** |
| Readiness verdict | **R04 READINESS — OWNER DECISION REQUIRED** |

> M-10 Option A is recorded in
> [`M-10_OWNER_DECISION_RECORD.md`](../owner-decision/M-10-ANDROID-SEPARATE-INSTALLATION/M-10_OWNER_DECISION_RECORD.md).
> M-10 does not approve R04 implementation. Remaining R04 items stay pending until separately
> authorized.

## 1. How to use this checklist

For each item, the owner should record one of:

- **APPROVE** — accept the recommendation.
- **APPROVE WITH CHANGES** — state the changes.
- **REJECT** — state the alternative.
- **DEFER** — keep R04 blocked.

A recommendation is provided for each item. The recommendation is not a decision.

## 2. M-10 separate-installation decisions

| # | Decision point | Recommendation | Owner decision | Status |
|---:|---|---|---|---|
| 1 | **Separate FormyJob installation** — accept `id.mfahmifauzy.formyjob` as a separate app, not an in-place TUNTAS update | **APPROVED by M-10** | Option A | **DECIDED** |
| 2 | **Coexistence with TUNTAS** — allow both apps to remain installed as separate packages | **APPROVED by M-10** | Option A | **DECIDED** |
| 3 | **No automatic private-data transfer** — accept that Room data, tokens, preferences, outbox, conflicts, and WorkManager data do not transfer | **APPROVED by M-10** | **NOT ALLOWED** | **DECIDED** |
| 4 | **Normal backend authentication** — FormyJob logs in, registers, or accepts invitations through the existing backend | **APPROVED by M-10** | Normal authentication | **DECIDED** |
| 5 | **Cache reconstruction** — FormyJob rebuilds its cache through supported API and synchronization flows | **APPROVED by M-10** | Supported API flows | **DECIDED** |
| 6 | **Preserve TUNTAS installation and data** — no clearing, transfer, or deletion during installation, testing, or rollback | **APPROVED by M-10** | **REQUIRED** | **DECIDED** |
| 7 | **Room v7 and migrations 1–7** — preserve database name `tuntas_local_cache`, version 7, migrations 1–7, entities, and no destructive fallback | **APPROVED by M-10** | **REQUIRED** | **DECIDED** |
| 8 | **Backup and rollback** — archive the accepted TUNTAS source, keep old and new APKs separate, and use non-destructive rollback | Preserve separately under R04 | — | **PENDING** |
| 9 | **Controlled-device testing** — authorize a named device or managed AVD and define the test scope | Requires separate authorization | — | **PENDING** |
| 10 | **No account promotion or authorization changes** — no SUPER_ADMIN grant, role change, or backend authorization change | **APPROVED by M-10** | **REQUIRED** | **DECIDED** |

The full reasoning for each item is in
[`../owner-decision/M-10-ANDROID-SEPARATE-INSTALLATION/M-10_OWNER_DECISION_PREPARATION.md`](../owner-decision/M-10-ANDROID-SEPARATE-INSTALLATION/M-10_OWNER_DECISION_PREPARATION.md).

## 3. Additional R04 authorization decisions

M-10 alone does not authorize source implementation. The following decisions are also required.

| # | Decision point | Recommendation | Owner decision | Status |
|---:|---|---|---|---|
| 11 | **R04 implementation authorization** — authorize the Android package/identity migration described in the preparation plan | **DEFER AFTER M-10**, with separate owner authorization | — | **PENDING** |
| 12 | **Build and test scope** — authorize JVM tests, instrumentation tests, and build commands for R04 | **APPROVE** a defined test scope after M-10 | — | **PENDING** |
| 13 | **Test environment** — name the controlled device or managed AVD and the API environment, if any | Provide a named device/AVD and environment before runtime tests | — | **PENDING** |
| 14 | **Room schema export handling** — preserve historical exports and add a new package/class path without rewriting history | **APPROVE** preserve-and-add | — | **PENDING** |
| 15 | **Source-class branding scope** — decide whether `TuntasApplication`, `TuntasDatabase`, `TuntasApi`, `TuntasApiClient`, `Theme.TUNTAS`, and related names are renamed in R04 or deferred | **DEFER class/theme renames** until the required identity migration is verified | — | **PENDING** |
| 16 | **Gradle API property scope** — decide whether `FORMYJOB_*` aliases are added and whether `TUNTAS_*` keys remain | **KEEP** `TUNTAS_*` compatibility inputs; add aliases only if separately approved | — | **PENDING** |
| 17 | **Launcher asset** — decide whether R04 uses the current placeholder icon or an M-03-approved FormyJob icon | **KEEP** the current placeholder until M-03 approval; do not claim final asset approval | — | **PENDING** |
| 18 | **Git write scope** — decide whether R04 may create commits or branches | **DEFER**; no Git write is authorized now | — | **PENDING** |
| 19 | **Backup location and retention** — approve the pre-R04 source archive and hash manifest | Provide an approved local backup location and retention period | — | **PENDING** |
| 20 | **Post-R04 acceptance** — define who accepts clean install, coexistence, authentication, cache reconstruction, sync, and rollback evidence | Name the acceptance reviewer and required evidence | — | **PENDING** |

## 4. Mandatory owner confirmations

Before R04 starts, the owner should explicitly confirm:

- [ ] TUNTAS private data must not be cleared or deleted.
- [ ] FormyJob will be installed as a separate application.
- [ ] No automatic local-data migration is expected.
- [ ] FormyJob will authenticate normally.
- [ ] Cache data will be reconstructed through supported API flows.
- [ ] Room version 7 and migrations 1–7 remain unchanged.
- [ ] No destructive Room fallback will be enabled.
- [ ] No backend, database, API, JWT, role, or synchronization change is authorized.
- [ ] No account promotion or SUPER_ADMIN grant is authorized.
- [ ] Builds and tests require a separate authorized scope.
- [ ] Publication and deployment remain not authorized.

These checkboxes are intentionally blank. They are not evidence of approval.

## 5. Items that are not part of R04

The following remain outside R04 and must not be bundled into the Android identity change:

- Website publication or release-mirror synchronization.
- DNS, hosting, or TLS changes.
- Backend display-name changes.
- PostgreSQL schema or data changes.
- Alembic migrations.
- JWT issuer/audience changes.
- Workspace role or SUPER_ADMIN changes.
- Synchronization behavior changes.
- Provider credential or dashboard changes.
- AdMob or monetization work.
- R05 deployment work.

## 6. Decision outcome

| Field | Current state |
|---|---|
| M-10 | **APPROVED — Option A** |
| R04 implementation authorization | **NOT GRANTED** |
| R04 source implementation | **NOT STARTED** |
| Android source changes | **NONE** |
| Builds or tests run for R04 | **NONE** |
| Owner approval recorded by this document | **NONE** |

## 7. Recommended next action

1. The M-10 Option A decision is recorded.
2. The owner separately authorizes the R04 implementation scope and test scope.
3. The owner resolves each remaining checklist item.
4. Only then may the preparation plan be executed.

Until those actions occur, R04 remains **NOT AUTHORIZED** and the Android baseline remains unchanged.
