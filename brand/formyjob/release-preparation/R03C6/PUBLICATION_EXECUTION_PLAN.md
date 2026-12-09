# R03C6 — Publication Execution Plan

## Publication state

**NO-GO — M-18 NOT AUTHORIZED**

This plan is an authorized procedure only for a future owner-approved cutover. It does not authorize
cutover or publication now.

## Pre-publication gates

1. R03C5 and R03C6 package review is complete.
2. Exact approved copy is unchanged.
3. M-03 asset rights evidence is complete for the exact publication set.
4. Trademark clearance or an explicit documented owner disposition is complete.
5. Domain ownership and DNS control are documented.
6. Hosting and account ownership are verified.
7. TLS and canonical host behavior pass public verification.
8. Public-asset hygiene and sensitive-data scans pass.
9. Release source and backup baselines are immutable and hashed.
10. M-18 separate owner publication authorization is recorded.

## Release artifact preparation

- Use only an owner-approved static artifact.
- Exclude deferred favicon SVG and legacy social assets unless separately authorized.
- Exclude the R03C.3 local copy until a production source/release artifact is explicitly approved.
- Preserve a content and hash manifest.
- Keep original protected `website/` and release-mirror files unchanged unless a separate source
  publication phase explicitly authorizes edits.
- Do not include environment files, credentials, private certificates, build artifacts, database
  dumps, signing materials, or historical private paths.

## DNS and deployment sequence

1. Owner confirms registrar/DNS ownership.
2. Owner confirms provider account and hostname selection.
3. Record existing DNS values and a rollback target.
4. Configure the static host and custom domain.
5. Verify provider ownership challenge records.
6. Apply only provider-issued DNS record values.
7. Verify DNS across multiple resolvers or public locations.
8. Verify TLS issuance and hostname match.
9. Deploy the immutable static artifact.
10. Verify page, assets, redirects, and metadata over HTTPS.
11. Record the final deployment revision and evidence.

No record value or deployment action is assumed or invented in R03C6.

## Post-deployment validation

- HTTP and HTTPS status;
- canonical host and redirects;
- HTML, CSS, JavaScript and asset status;
- exact title, tagline, product description, 18 copy sections and navigation;
- favicon/social behavior only after the exact asset set is authorized;
- browser layout and interaction;
- accessibility limitations and owner dispositions;
- monitoring or availability owner;
- rollback procedure availability.

## Rollback procedure

1. Stop further DNS or content changes.
2. Restore the last verified static artifact.
3. Restore prior DNS values only to their documented pre-cutover target.
4. Preserve the failed deployment evidence and mismatch details.
5. Reverify HTTPS and public availability.
6. Do not force-push or rewrite Git history.

## Explicitly excluded actions

R03C6 does not:

- commit or push;
- synchronize mirrors;
- publish the website;
- configure DNS or TLS;
- create a production hosting service;
- switch Android API configuration;
- run database migrations;
- start R04 or R05.
