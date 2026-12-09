# PHASE R03C.2.1 — Owner Decision Record

| Field | Value |
|---|---|
| Phase | R03C.2.1 — Owner Decision Recording and Local Change-Control Preparation |
| Decision date | 2026-12-06 |
| Record status | RECORDED — R03C.3 IMPLEMENTATION NOT AUTHORIZED |
| Mode | Documentation, local backup and local Git preparation only |

> This record captures the owner decisions dated 2026-12-06. It does not authorize website source
> changes, publishing, DNS, hosting, TLS, canonical, redirect or provider configuration.

## D1 — Logo presentation

**APPROVED**

- Use the original standalone SVG symbol.
- Use HTML text for the `FormyJob` wordmark.
- Do not use a system-font-dependent SVG wordmark.
- Do not require a bundled external font.
- The lockup format is approved.

Specific symbol, icon, favicon, social asset and usage-right approval remain under M-03.
No existing or candidate asset is approved merely because it exists.

## D2 — Public website language

**APPROVED**

Indonesian is the primary public landing-page language.

Preserve this exact English tagline as an explicit exception:

```text
Organize Work. Move Forward Together.
```

Do not translate or modify the tagline.

Public navigation, feature explanations, descriptions and other copy must use Indonesian unless the
copy is the approved English tagline or an appropriately treated technical product name.

The approved exact Indonesian product description is:

```text
FormyJob adalah platform yang sedang dikembangkan untuk membantu individu dan tim mengelola pekerjaan, proyek, tugas, serta tindak lanjut dalam satu alur kerja yang terorganisasi.
```

Technical names remain:

- Personal Workspace
- Team Workspace
- Task
- Matter
- Follow-up
- Offline-first

Indonesian explanatory labels should accompany these terms when they improve comprehension.

## D3 — SEO description delegation

**OWNER DELEGATION RECORDED**

Copilot may recommend the best of the five existing R03C.2 SEO candidates. The recommendation is not
owner approval and remains:

**PROPOSED — PENDING OWNER APPROVAL**

The approved 179-character product description is not changed. The recommendation is recorded in
[`PHASE_R03C_2_1_SEO_RECOMMENDATION.md`](PHASE_R03C_2_1_SEO_RECOMMENDATION.md).

## D4 — Landing-page hosting

**APPROVED**

- Static hosting platform: GitHub Pages.
- Primary intended URL: `https://formyjob.my.id/`.
- Domain: `formyjob.my.id`.

This decision does not approve or verify DNS, GitHub Pages custom-domain configuration, TLS,
canonical metadata, redirects or publication.

No DNS record, provider setting or public availability claim may be made in this phase.

## D5 — Accessibility

**APPROVED — CORRECTION DIRECTION ONLY**

Implement five correction directions in a later implementation:

1. Focus indicator contrast.
2. Focus indicator contrast on light surfaces.
3. Primary button text contrast.
4. Card-index text contrast.
5. JavaScript failure-safe content visibility.

Required thresholds:

- Normal text: at least 4.5:1.
- Large text: at least 3:1.
- Non-text controls: at least 3:1.

Source CSS or JavaScript modification is not authorized in R03C.2.1.

## D6 — Version control location

**APPROVED**

Use `C:\Project\TUNTAS` for local Git version control.

The separate `C:\Project\TUNTAS-private-clone` remains separate and untouched. No copy or merge is
authorized.

Local Git initialization is permitted only after successful website backup and verification. The
following remain prohibited:

- `git add`
- commits
- push
- pull
- remote add or remote URL changes
- branch switching
- force operations
- repository rename
- `.gitignore` changes
- GitHub credential configuration

## Technical consequences

| Area | Consequence |
|---|---|
| Brand lockup | Symbol may be paired with HTML text; no font-dependent SVG wordmark |
| Website copy | Indonesian is primary; approved English tagline remains English |
| Technical terms | Personal Workspace, Team Workspace, Task, Matter, Follow-up and Offline-first remain intact |
| SEO | Copilot recommendation remains proposed until explicit owner approval |
| Hosting | GitHub Pages is selected, but no operational custom-domain work is authorized |
| Accessibility | Five correction directions are approved; source implementation is deferred |
| Git | Local repository metadata is permitted; no remote or commit is authorized |
| Historical reports | R03B, R03B-DOCS, R03C.0, R03C.1 and R03C.2 remain unchanged |

## Remaining independent gates

- M-03: individual asset rights, final artwork and usage approval.
- M-04: exact English tagline remains approved.
- M-05: exact description and Indonesian primary language approved; remaining copy and SEO pending.
- M-12: domain/hosting/TLS/DNS/public verification remains pending.
- M-18: remote authentication, repository connection, commit, push and publication remain pending.
- R03C.3: static source implementation remains unauthorized.

## Evidence

- [`R03C.2 SEO candidates`](approval-candidates/R03C.2/SEO_DESCRIPTION_OPTIONS.md)
- [`R03C.0 readiness report`](PHASE_R03C_READINESS_REPORT.md)
- [`R03C.1 owner decision record`](PHASE_R03C_1_OWNER_DECISION_RECORD.md)
- [`R03C.2 implementation report`](PHASE_R03C.2_IMPLEMENTATION_REPORT.md)
- [`Gate status`](PHASE_R03C_2_1_GATE_STATUS.md)
