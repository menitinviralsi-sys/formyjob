# PHASE R03C.2.3 — Social Image Revision & Asset Provenance Follow-up

| Field | Value |
|---|---|
| Project | FormyJob |
| Phase date | 2026-12-06 |
| Mode | Isolated asset creation and documentation only |
| Verdict | **READY FOR OWNER SOCIAL IMAGE REVIEW** |
| Production use | **NOT AUTHORIZED** |

## 1. Files inspected

Read and inspected:

- [`approval-candidates/R03C.2/ASSET_APPROVAL_CATALOG.md`](approval-candidates/R03C.2/ASSET_APPROVAL_CATALOG.md)
- [`approval-candidates/R03C.2/ASSET_PROVENANCE_REGISTER.md`](approval-candidates/R03C.2/ASSET_PROVENANCE_REGISTER.md)
- [`approval-candidates/R03C.2/PUBLIC_COPY_DECK.md`](approval-candidates/R03C.2/PUBLIC_COPY_DECK.md)
- [`approval-candidates/R03C.2.2/ASSET_APPROVAL_CHECKLIST.md`](approval-candidates/R03C.2.2/ASSET_APPROVAL_CHECKLIST.md)
- [`PHASE_R03C.2.2_OWNER_DECISION_RECORD.md`](PHASE_R03C.2.2_OWNER_DECISION_RECORD.md)
- [`PHASE_R03C.2.2_GATE_STATUS.md`](PHASE_R03C.2.2_GATE_STATUS.md)
- [`PHASE_R03C.2.3_PREPARATION_PLAN.md`](PHASE_R03C.2.3_PREPARATION_PLAN.md)
- [`BRAND_GUIDELINES.md`](BRAND_GUIDELINES.md)

The original social PNGs were opened and visually inspected before creation. Both contain the
system-font-dependent tagline treatment and have identical source hashes.

## 2. Original source hashes

| Original file | SHA-256 before work | SHA-256 after work | Result |
|---|---|---|---|
| `approval-candidates/R03C.2/social/formyjob-og-candidate-1200x630.png` | `E5591505FC96EF38F20B2A88EF15BF5ED1B982306F4267F35D8058906664E9E4` | `E5591505FC96EF38F20B2A88EF15BF5ED1B982306F4267F35D8058906664E9E4` | Unchanged |
| `approval-candidates/R03C.2/social/formyjob-social-preview-candidate.png` | `E5591505FC96EF38F20B2A88EF15BF5ED1B982306F4267F35D8058906664E9E4` | `E5591505FC96EF38F20B2A88EF15BF5ED1B982306F4267F35D8058906664E9E4` | Unchanged |
| `approval-candidates/R03C.2/logo/formyjob-symbol-candidate.svg` | `5E7255BEB4EC42415C92E550F7E9563681B9271610977CD061D13E4D0A0ECC1A` | `5E7255BEB4EC42415C92E550F7E9563681B9271610977CD061D13E4D0A0ECC1A` | Unchanged |

The complete 25-file R03C.2 candidate manifest was rechecked: **0 mismatches**.

## 3. New isolated candidate inventory

| File | Dimensions | SHA-256 | Status |
|---|---:|---|---|
| [`formyjob-og-concept-a-light-network.png`](approval-candidates/R03C.2.3/formyjob-og-concept-a-light-network.png) | 1200 x 630 | `3963B0D631535EDBA95BC2B38B56F12BB45BABA812DDE0EB1BFAECEEB9FAC999` | **PROPOSED — PENDING OWNER APPROVAL** |
| [`formyjob-og-concept-b-dark-flow.png`](approval-candidates/R03C.2.3/formyjob-og-concept-b-dark-flow.png) | 1200 x 630 | `F9813D058855469CD1F5115F024D014B838005BE2E7922ECCA6788B96B30258A` | **PROPOSED — PENDING OWNER APPROVAL** |
| [`SOCIAL_IMAGE_COMPARISON_PREVIEW.png`](approval-candidates/R03C.2.3/SOCIAL_IMAGE_COMPARISON_PREVIEW.png) | 2430 x 630 | `517EEE57DB84620C2D9A0CDC53EAA847414E08420BFD39005978D7C7C98BBE1D` | Reference preview only |

Both alternatives are visually distinct, use the approved standalone symbol geometry and
Concept B palette, and contain no embedded text. Candidate A uses a centered, light-surface
network treatment. Candidate B uses a dark surface, a left-positioned symbol and a directional
connected path. Neither modifies or replaces an original.

The owner-facing catalog, candidate previews, design rationale and selection field are in
[`SOCIAL_IMAGE_APPROVAL_CATALOG.md`](approval-candidates/R03C.2.3/SOCIAL_IMAGE_APPROVAL_CATALOG.md).
Detailed source, generation, font, dependency, license-evidence and hash records are in
[`ASSET_PROVENANCE_UPDATE.md`](approval-candidates/R03C.2.3/ASSET_PROVENANCE_UPDATE.md).

## 4. Provenance findings

- Both candidates derive their symbol geometry from the owner-approved R03C.2 standalone SVG.
  The SVG's coordinates, fills and strokes were translated to Pillow drawing primitives; the
  symbol was not rasterized using a dedicated SVG renderer.
- Backgrounds, connector routes, rings and nodes were newly drawn for these proposals.
- Generation used local Python and Pillow 13.0.0. Pillow is a generation-time tool, not an embedded
  asset dependency.
- No font was loaded or used. There is no text, tagline, hostname, external link, fake screenshot,
  testimonial, statistic, availability claim or unapproved translation.
- No third-party artwork or font was introduced. The underlying symbol's rights evidence remains
  open; use of a local image library does not establish artwork rights.
- D6 remains **OWNER ACKNOWLEDGED — EVIDENCE NOT CLOSED**. D7 trademark/name clearance remains
  **PENDING**.

## 5. Validation evidence

| Check | Actual result |
|---|---|
| Candidate PNG readability | **PASS** — both opened and decoded with Pillow |
| Exact candidate dimensions | **PASS** — both 1200 x 630 RGB |
| Comparison preview readability | **PASS** — 2430 x 630 RGB |
| Nonblank check | **PASS** — all three images contain varied pixel content |
| Candidates distinct | **PASS** — different SHA-256 values and visibly distinct compositions |
| Text/metadata chunks | **PASS** — no PNG text chunks or metadata; visual review confirms no embedded text |
| External hostname / unapproved copy | **PASS** — generated only from geometric shapes; no text was drawn |
| R03C.2 original asset hashes | **PASS** — all 25 manifest entries match; 0 mismatches |
| Original social hashes | **PASS** — both match the recorded identical SHA-256 |
| Relative Markdown links | **PASS** — 0 broken links |
| Secret-pattern scan of new Markdown | **PASS** — 0 matches |
| Website and release mirror | **PASS** — all 12 files match the pre-existing backup SHA-256 manifest |
| Production integration / publication | **NOT PERFORMED** |

The images were generated without typography or metadata. The visual review was also performed
directly on each individual PNG and on the comparison preview.

## 6. Remaining owner and legal gates

1. Owner must select Candidate A, Candidate B, or neither/request changes in the catalog.
2. Both social image candidates remain unapproved until the owner decides on a specific candidate.
3. Rights/provenance evidence remains open; no legal or third-party rights clearance is claimed.
4. Trademark/name clearance remains **PENDING**.
5. Separate web icon PNG scope remains **PENDING**.
6. DNS, hosting and TLS for `formyjob.my.id` remain unverified and unmodified.
7. M-18 release/publication remains **NOT AUTHORIZED**.
8. R03C.3 website implementation remains **NOT AUTHORIZED**.

## 7. Production and scope confirmation

- The R03C.2 originals and R03C.2.2 checklist were not modified.
- No R03A assets were written or modified.
- No files in `website/` or `github-pages-release/` were changed; all 12 files match the pre-existing
  backup manifest.
- No Android, backend, database, `.env`, secrets, DNS, hosting, TLS, Git remote, publication or
  deployment changes were made.
- No Git add, commit, push, pull or reset was run.
- R03C.3 was not started.

## 8. Exact recommended next step

**Pause for owner review.** Ask the owner to select Candidate A, Candidate B, or neither in the
catalog. Keep both PNGs isolated and pending. Only after a specific candidate is owner-approved
should a separate authorization request be considered for any production integration; that
authorization must not be inferred from this review package. Keep trademark, provenance,
web-icon, operational hosting and publication gates independently open.

## 9. Verdict

**READY FOR OWNER SOCIAL IMAGE REVIEW**

This verdict covers review readiness only. It does not approve the candidate assets, close rights
or trademark evidence, authorize source integration, or authorize R03C.3.

## Additive owner selection update — 2026-12-06

Owner selection is now recorded in
[`PHASE_R03C.2.3.1_OWNER_SELECTION_RECORD.md`](PHASE_R03C.2.3.1_OWNER_SELECTION_RECORD.md):

- Candidate B — Dark Flow selected.
- Candidate A not selected; retained as a historical alternative.
- Production authorization remains **NOT AUTHORIZED**.
- Rights/provenance remains **OWNER ACKNOWLEDGED — EVIDENCE NOT CLOSED**.
- Trademark remains **PENDING**.

This selection update does not alter either candidate PNG or authorize production use.
