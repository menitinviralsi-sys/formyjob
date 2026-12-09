# PHASE R03C.2.3 — Social Image Revision & Asset Provenance Follow-up

| Field | Value |
|---|---|
| Status | **PROPOSED — NOT STARTED** |
| Purpose | Prepare social image alternatives and improve provenance evidence after D5 |
| Current source candidates | Present at the R03C.2 paths listed below, verified on 2026-12-06 |
| Next action | Owner authorization to begin R03C.2.3 |

> This is a proposed asset-preparation phase only. It is not website implementation, publication,
> trademark clearance, or approval of revised social assets.

## 1. Scope

1. Locate and hash the original R03C.2 social candidate binaries:
   - `approval-candidates/R03C.2/social/formyjob-og-candidate-1200x630.png`
   - `approval-candidates/R03C.2/social/formyjob-social-preview-candidate.png`
2. If either original is unavailable, report **BLOCKED** and request the original asset package.
   Do not recreate, substitute or relabel a replacement as the original.
3. If both originals are available, prepare revised alternatives only under a new isolated
   `approval-candidates/R03C.2.3/` directory.
4. Preserve the exact approved tagline:

   ```text
   Organize Work. Move Forward Together.
   ```

5. Document actual font and asset provenance, including which rendering environment produced any
   rasterized text. Do not claim rights not evidenced.
6. Generate a review preview only from actual candidate files created in the authorized phase.
7. Leave all revised assets **PROPOSED — PENDING OWNER REVIEW**.
8. Keep trademark/name clearance as a separate **PENDING** gate.

## 2. Non-goals

- No modification to `website/` or `github-pages-release/`.
- No canonical/social metadata changes.
- No DNS, GitHub Pages configuration, TLS, hosting or publication.
- No R03C.3 website source implementation.
- No asset approval by the phase report.
- No trademark, copyright or font-license legal opinion.

## 3. Proposed work sequence and evidence

| Step | Work | Evidence |
|---:|---|---|
| 1 | Verify original candidate paths and SHA-256 values | Input inventory and hashes |
| 2 | Stop if an original is absent or unreadable | Blocked report; request original package |
| 3 | Prepare alternatives from available originals and approved exact tagline | Isolated output inventory |
| 4 | Record font source, font dependency, software/environment, and rights evidence status | Provenance register |
| 5 | Verify dimensions, text, contrast, blank-image state and no embedded unverified host | Validation report |
| 6 | Produce comparison preview from the actual alternatives | Preview PNG and hash |
| 7 | Record all choices as pending owner review | Owner approval checklist |

## 4. Approval and release gates

- D5 social image decision: **REVISION REQUIRED** until owner reviews specific output.
- D6 rights/provenance: **ACKNOWLEDGED — EVIDENCE NOT CLOSED**.
- D7 trademark: **PENDING** and independent of image preparation.
- M-03: remains **PARTIALLY APPROVED / BLOCKED** until remaining asset/provenance gates close.
- M-18: publication remains **NOT AUTHORIZED**.
- R03C.3: source implementation remains **NOT AUTHORIZED**.

Stop after preparing review evidence and wait for owner decision.

## Execution record — 2026-12-06

The isolated R03C.2.3 review package has been prepared. Two text-free 1200 x 630 proposals, a
comparison preview, asset provenance update, and owner selection catalog are recorded in
[`approval-candidates/R03C.2.3/`](approval-candidates/R03C.2.3/).

The proposals remain **PROPOSED — PENDING OWNER APPROVAL**. No production integration, publication,
or R03C.3 implementation is authorized. See the
[R03C.2.3 implementation report](PHASE_R03C_2_3_IMPLEMENTATION_REPORT.md) for hashes and validation.
