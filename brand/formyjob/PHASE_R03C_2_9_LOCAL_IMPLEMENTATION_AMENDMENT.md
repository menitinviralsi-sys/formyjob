# PHASE R03C.2.9 — Proposed R03C.0 Local-Implementation Amendment

| Field | Value |
|---|---|
| Project | FormyJob |
| Proposal date | 2026-12-06 |
| Proposal status | **PROPOSED — PENDING OWNER APPROVAL** |
| R03C.0 amendment applied | **NO** |
| R03C.3 source implementation | **NOT AUTHORIZED** |
| Production/publication gates | **UNCHANGED — BLOCKED / NOT AUTHORIZED** |

This is a proposal only. The existing R03C.0 entry gate remains in force unless the owner explicitly
approves a dated amendment and separately authorizes source modification. This document does not
approve or perform any website edit.

## 1. Decision under review

R03C.0 section 14.1 currently requires the relevant M-03/M-04/M-05/M-12 and implementation-plan
conditions to close before source implementation. Some operational conditions (DNS/TLS) are not
technically required for an isolated localhost preview. Some asset-rights risks can be contained by
excluding the unresolved image assets. A production/publication gate is therefore not identical to
a carefully isolated local-development gate.

**Assessment:** restricted local work appears technically containable, but it is not legal
clearance and is not authorized by this proposal. Without owner approval and the safeguards below,
R03C.0 still blocks source edits.

## 2. Formal amendment text proposed for owner decision

The owner may approve adding the following exception to R03C.0 section 14.1. It is not effective
until approved:

> **Proposed local-only exception:** The owner may separately authorize a restricted, non-publishing
> R03C.3 local development copy before closure of trademark, DNS/TLS, Candidate B production
> authorization, or rights evidence for assets that are excluded from that copy. This exception is
> limited to the exact approved copy/title, text-only FormyJob wordmark treatment, and cleared
> Concept B color tokens. Any asset without documented rights evidence and specific use approval
> must be omitted. The local copy must not contain a canonical/custom-domain URL, public social
> image integration, production credentials/data, or deployment configuration. The verified
> website backup must be preserved and independently checked before and after the work. The
> exception does not authorize publication, deployment, DNS/TLS/provider changes, release-mirror
> synchronization, commit, or push. Each of those remains subject to its existing separate owner
> gate.

## 3. Proposed local-only authorization conditions

All conditions below would be required even if the owner accepts the amendment:

1. Owner explicitly approves this amendment in writing, including its scope and date.
2. Owner separately authorizes the exact R03C.3 source changes; amendment approval alone is not
   source-edit permission.
3. Owner acknowledges that FormyJob trademark status remains **PENDING**. Any local use of the
   name/title is internal evaluation, not legal clearance or permission for public use.
4. Work is performed in an isolated, non-publishing copy of `website/`; the
   `github-pages-release/` mirror is excluded and remains byte-identical to its baseline.
5. The work copy is available only on loopback/local host; no LAN/public bind, external hosting,
   or public preview URL.
6. Preserve the verified backup archive and its manifest. Capture pre-edit and post-edit hashes.
   Stop on mismatch; do not overwrite or automatically roll back the original source or mirror.
7. Use only exact approved copy, including the M-20 title and approved SEO description. Do not add
   unreviewed claims, terminology, dates, prices, metrics, or production-readiness statements.
8. Omit the unresolved D1/D2 logo images and D4 favicon assets unless their rights evidence closes
   and their exact integration is separately approved. The D3 text-only lockup may be used only
   after the owner accepts the local trademark-risk boundary above.
9. Exclude Candidate B from HTML, Open Graph/Twitter metadata, screenshots intended for public
   sharing, and any production output. It remains **OWNER SELECTED — NOT PRODUCTION AUTHORIZED**.
10. Do not set or claim the canonical host `formyjob.my.id`; omit canonical, sitemap, absolute
    Open Graph URL, and custom-domain metadata. Do not add DNS/TLS/Pages instructions or values
    that have not been verified from actual settings.
11. Do not add a web manifest, PWA behavior, service worker, or the separately pending web-icon
    paths.
12. Keep M-18 release/publication, deployment, DNS, hosting, TLS, provider settings, commit, and
    push gates closed. No production configuration or credentials are used.
13. Run the required local accessibility/responsive/browser checks and retain owner-reviewed
    evidence before considering any later release proposal.

If any condition cannot be met, local source work remains blocked.

## 4. Gate-by-gate amendment assessment

| Pending item | Local-only proposal | Public release consequence |
|---|---|---|
| Outstanding rights evidence for D1/D2/D4 | Technically containable only by excluding all unresolved images and using no derivative of them. D1/D2/D4 asset integration remains blocked. | **BLOCKS** use/publication of any uncleared asset until rights evidence and specific approvals close. |
| Trademark/name clearance | Does not technically prevent a private local layout review, but local textual use still carries unassessed legal risk. Requires explicit owner risk acknowledgement. | **BLOCKS** public brand release until appropriate clearance evidence or a separately documented owner risk decision; neither is provided here. |
| DNS ownership and TLS | Not required for a loopback-only static preview if no absolute/canonical/custom-domain metadata is included. | **BLOCKS** canonical-domain claims, custom-domain metadata, cutover, and external availability claims until verified. |
| Candidate B production authorization | Not required if the file is wholly omitted from markup and metadata. | **BLOCKS** production social/OG image use until exact asset rights and production authorization are documented. |
| M-05 copy/title | Exact 18-section package and descriptions are approved; M-20 approves the exact page-title value only. Use no other unapproved copy. | Any altered/unreviewed public copy remains blocked pending owner approval. |
| Explicit plan/source authorization | **Still required**; the proposed amendment does not grant it. | **Still required**, separately from publication authorization. |
| M-18 publication | Not needed for private work; remains closed. | **BLOCKS** commit/release/push/publication/deployment under current decisions. |

## 5. Production gates that this amendment must not weaken

Even after any local-only work is authorized or completed, all of the following remain independent
release blockers until their own evidence/approval is recorded:

- M-03 rights evidence and specific production asset approvals for every asset to be used.
- Trademark review/clearance or a documented owner risk decision; no legal opinion is implied.
- M-12 registrar/domain ownership, DNS-zone control, actual GitHub Pages custom-domain verification,
  exact provider-required records, HTTPS/TLS, and intended apex/`www` behavior.
- D5/Candidate B production authorization, or an owner-approved alternative; no social asset is
  cleared by this proposal.
- Explicit M-18 publication/release authorization, including mirror and deployment scope.
- Accessibility, responsive, browser, metadata, asset, and rollback acceptance.
- M-14 remains separate; no API host, API deployment, or API TLS claim is authorized.

No phase transition or publication is implied.

## 6. Proposed local-only implementation work plan

This is a future sequence only. It must not be executed before the amendment and source work are
separately approved.

**Precondition:** verify the backup archive/hash and create a scoped working copy separate from the
release mirror. Record the approved source file list and ensure the preview is loopback-only.

1. **HTML title:** apply only `FormyJob: Platform Pengelolaan Pekerjaan dan Proyek` in the local
   preview. Do not add a canonical URL, absolute host, or public Open Graph URL.
2. **SEO description:** apply only the exact approved 111-character description:
   `FormyJob membantu individu dan tim mengatur pekerjaan, tugas, proyek, serta tindak lanjut secara terorganisasi.`
3. **Symbol and HTML wordmark:** use the D1 SVG only if its rights evidence closes and integration
   is explicitly approved. Otherwise omit the symbol; text-only `FormyJob` is conditional on
   owner acceptance of the pending-trademark local-use risk.
4. **Indonesian navigation:** implement only the six approved labels and mappings; do not rename or
   remove existing anchors outside the approved mapping.
5. **Six anchors:** make `#beranda`, `#pekerjaan`, `#ruang-kerja`, `#cara-kerja`, `#prinsip`, and
   `#status` resolve; preserve existing anchors such as `#fitur`, `#untuk-siapa`, and `#tentang`.
6. **18 copy sections:** use the reviewed package verbatim, including the approved Offline-first
   paragraph, tagline, product description, and status qualifiers. Add no new claims.
7. **Concept B colors:** use the approved palette and recalculate every text, surface, and
   interactive contrast combination changed by the implementation.
8. **Favicon:** use only the exact D4 candidate files if rights evidence and integration approval
   close. Otherwise omit FormyJob favicon references and assets. Do not add PWA/web-icon assets.
9. **Primary-button contrast:** reach at least 4.5:1 for white button text at every gradient stop
   or use an approved compliant solid color; remeasure the final rendering.
10. **Focus indicators:** achieve at least 3:1 against adjacent surfaces and remeasure on white and
    `#F4F7FB`.
11. **Card-index contrast:** achieve at least 4.5:1 or change size/weight as approved and remeasure.
12. **Failure-safe reveal behavior:** keep content visible unless JavaScript initialization
    succeeds; add enhancement state only after the script is ready.
13. **Responsive behavior:** test 320, 360, 390, 414, 768, 1024, 1280, 1440, and 1920 px for
    overflow, clipping, and usable layout.
14. **Keyboard navigation:** test skip link, logical DOM order, mobile-menu Escape/focus return,
    visible focus, and absence of keyboard traps.
15. **Reduced motion:** verify the page remains understandable and content visible with
    `prefers-reduced-motion: reduce`.
16. **Forced colors:** verify links, controls, focus, hero/status surfaces, and non-color-only
    meaning in forced-colors mode.
17. **No-JavaScript test:** load with JavaScript disabled and confirm all 18 sections and navigation
    content remain visible and usable.
18. **Partial-JavaScript failure tests:** block, delay, or fail `main.js` after any inline class
    change; confirm all 13 previously audited reveal items remain visible.
19. **Local screenshots and owner review:** capture only from the isolated local preview; annotate
    viewport/browser and test state; obtain owner review before considering further work. Do not
    publish or upload screenshots.
20. **Verified rollback:** verify working-copy hashes against the recorded baseline; test restore
    from the preserved archive in an isolated location. Do not alter the original release mirror or
    perform destructive Git operations.

The known R03C.0 defects requiring measured correction are focus contrast 2.72:1 on white and
2.53:1 on `#F4F7FB`, primary-button white-text contrast 3.85:1, card-index contrast 4.43:1, and
13/13 reveal items hidden when `main.js` fails after the `js` class is added. These are previous
audit findings, not measurements repeated in R03C.2.9.

## 7. Owner decision required

- [ ] **Approve** the local-only amendment text and its safeguards.
- [ ] **Reject** the amendment; current R03C.0 gates continue to block all source changes.
- [ ] Separately authorize the R03C.3 source scope only after the amendment decision.
- [ ] Confirm owner acceptance of local textual FormyJob use while trademark remains pending, or
  require that brand text/title also be excluded.
- [ ] Confirm that unresolved D1/D2/D4/D5 assets remain excluded until their independent gates
  close.

Until written approval is recorded, status remains **PROPOSED — NOT APPLIED** and R03C.3 remains
**NOT AUTHORIZED**.

## References

- [R03C.0 readiness report](PHASE_R03C_READINESS_REPORT.md)
- [R03C.2.7 implementation entry gate](PHASE_R03C_2_7_IMPLEMENTATION_ENTRY_GATE.md)
- [R03C.3 implementation plan](PHASE_R03C_3_IMPLEMENTATION_PLAN.md)
- [R03C.2.9 asset evidence audit](PHASE_R03C_2_9_ASSET_EVIDENCE_AUDIT.md)
- [R03C.2.9 owner input checklist](PHASE_R03C_2_9_OWNER_INPUT_CHECKLIST.md)
