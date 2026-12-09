# PHASE R03C-CI — Evidence Manifest

| Field | Value |
|---|---|
| Project | FormyJob |
| Phase | **R03C-CI — Canonical Website Local Integration** |
| Manifest date | 2026-12-08 (UTC) |
| Package root | `brand/formyjob/owner-decision/R03C-CANONICAL-INTEGRATION/` |
| QA verdict | **LOCAL QA PASS — FORMAL HTML/CSS VALIDATION BLOCKED** |
| Publication / Git writes | **NOT AUTHORIZED / NOT PERFORMED** |

This manifest records the source, backup, QA, and documentation evidence produced by R03C-CI. All
hashes are SHA-256 in lowercase hexadecimal. No evidence was fabricated, downloaded, or taken from a
public host.

## 1. Canonical website source after implementation

| File | Bytes | SHA-256 |
|---|---:|---|
| `website/index.html` | 9,683 | `2f845b4c29a73fed0902889faf13879e997a253f4eed097a2c8de1de3bdbf004` |
| `website/README.md` | 3,599 | `73a7ae0e60bd3da0dfaad6b28605666949e1b0162a79f440a68facb3c7fc8e85` |
| `website/assets/css/styles.css` | 8,262 | `238631fcbe3dcc9fe8cbd642e29d0b6fb36a8caec208bdb5c6da0bfa00af8105` |
| `website/assets/js/main.js` | 1,132 | `f4ed87c79e3f9efaa4761d29f1a1494b61aea3b3fd5bf7d4a9500a17c128bd52` |
| `website/assets/favicon.svg` | 706 | `90baa27776dfa45727ef81fe10a946eb1055d421fb220fd7978833fca595641b` |
| `website/assets/og-image.png` | 150,703 | `788a822624a2c59414e2bbbd0bc78011bba3c10668dcb7ac03c65635f4f79c6a` |

The last two files are preserved legacy assets and are not referenced by the page.

## 2. Canonical website source before implementation

| File | Bytes | SHA-256 |
|---|---:|---|
| `website/index.html` | 36,253 | `3c9e42284e393653c47db6917aeeafa9dd92a1cc8adec2c6b7a4cf59f4d148f4` |
| `website/README.md` | 6,382 | `6dfd21c3d6cd735777fbe08d4a291a47ff4e30acc7a5928c3e8496ed1011a856` |
| `website/assets/css/styles.css` | 51,130 | `f1431fd8d9f69392f999bfa4861f76ca91d7e5ff40bb6f1092764c52c544d000` |
| `website/assets/js/main.js` | 6,383 | `0475b005c942afee744ad8e70c4f5e7f8b63aa14003c64c908fcdf8851446491` |
| `website/assets/favicon.svg` | 706 | `90baa27776dfa45727ef81fe10a946eb1055d421fb220fd7978833fca595641b` |
| `website/assets/og-image.png` | 150,703 | `788a822624a2c59414e2bbbd0bc78011bba3c10668dcb7ac03c65635f4f79c6a` |

## 3. Approved implementation reference

Source: `brand/formyjob/local-preview/R03C3/`. Re-verified unchanged after implementation.

| File | Bytes | SHA-256 |
|---|---:|---|
| `index.html` | 9,683 | `2f845b4c29a73fed0902889faf13879e997a253f4eed097a2c8de1de3bdbf004` |
| `README.md` | 1,208 | `8fd3fe091501a472d21992fb74bdd0aba06bc24db6ccc1fb1766411b2e859a5f` |
| `assets/css/styles.css` | 8,262 | `238631fcbe3dcc9fe8cbd642e29d0b6fb36a8caec208bdb5c6da0bfa00af8105` |
| `assets/js/main.js` | 1,132 | `f4ed87c79e3f9efaa4761d29f1a1494b61aea3b3fd5bf7d4a9500a17c128bd52` |
| `assets/favicon.svg` | 706 | `90baa27776dfa45727ef81fe10a946eb1055d421fb220fd7978833fca595641b` |
| `assets/og-image.png` | 150,703 | `788a822624a2c59414e2bbbd0bc78011bba3c10668dcb7ac03c65635f4f79c6a` |

## 4. Decision package verified unchanged

Source: `brand/formyjob/owner-decision/R03C-CANONICAL-INTEGRATION/`.

| File | Bytes | SHA-256 |
|---|---:|---|
| `README.md` | 6,971 | `51a8dcbab22bdf2d9b98aea460a7723da4a7f600087ff1775bf9f8d81055d060` |
| `CANONICAL_INTEGRATION_DECISION.md` | 12,306 | `9d6f30a50d7befaa66438a33d68c84834adc348c8ab9b85032f985c9b9e7ccae` |
| `PROPOSED_PHASE_CHARTER.md` | 11,774 | `fab7dbab30077e478983e55cf3542f0116784bc38cfdcdc21331a5f20c35492d` |
| `OWNER_APPROVAL_CHECKLIST.md` | 9,411 | `393eab0c5f22b4a8bc725be30e9bd418e7ed952f1a6b83dc3725b3d6221e7170` |
| `DEPENDENCY_AND_GATE_MATRIX.md` | 13,159 | `7c9910e8cb5e8302b383fec4c200679d3049072ef8330b9866608857e98647dd` |
| `CHANGE_CONTROL_PROPOSAL.md` | 10,549 | `d02549f768a3220159abbb1558dadde314e3138278792f66620d0fba2d7dbae3` |
| `IMPLEMENTATION_REPORT.md` | 16,679 | `f7d0b58cdb7c7bc2e6df44b9995e611fa3316633cf6d5ef7a46f2a56bb07497c` |

## 5. Protected release mirror verified unchanged

Source: `github-pages-release/`.

| File | Bytes | SHA-256 |
|---|---:|---|
| `index.html` | 36,253 | `3c9e42284e393653c47db6917aeeafa9dd92a1cc8adec2c6b7a4cf59f4d148f4` |
| `assets/css/styles.css` | 51,130 | `f1431fd8d9f69392f999bfa4861f76ca91d7e5ff40bb6f1092764c52c544d000` |
| `assets/js/main.js` | 6,383 | `0475b005c942afee744ad8e70c4f5e7f8b63aa14003c64c908fcdf8851446491` |
| `assets/favicon.svg` | 706 | `90baa27776dfa45727ef81fe10a946eb1055d421fb220fd7978833fca595641b` |
| `assets/og-image.png` | 150,703 | `788a822624a2c59414e2bbbd0bc78011bba3c10668dcb7ac03c65635f4f79c6a` |
| `PUBLISH_TO_GITHUB.md` | 4,190 | `fe4f95b26a0c5cc4482c87794af6d6e17c7728ce3af57d3b0814411357951eaa` |

## 6. Backup artifacts

| Item | Bytes | SHA-256 |
|---|---:|---|
| Historical archive `R03C-pre-implementation.zip` | 340,779 | `be1de600942d228e62a23106aedebbfd4056fe3e645d71c50ce5d61f07cee259` |
| Phase archive `R03C-CI-pre-implementation.zip` | 172,121 | `c5365b3e574874a8577d5bbc9508423ceabd3da66d6620141324925ea79c2d23` |
| `PRE_IMPLEMENTATION_HASHES.txt` | 640 | `568399d5b70b26c6bc93f14af60c24ebe6da3d2788ff64423519e44b213d3144` |
| `RESTORE_INSTRUCTIONS.md` | 1,174 | `b79c3f2becbaf76a94cce75fdccbe8bf918c2b11e805293df20c92ef48055c49` |

Extraction verification: `%TEMP%\R03C-CI-backup-verify-20261208T151214Z`; all six extracted files
matched their recorded hashes and sizes. **PASS**.

## 7. QA evidence — canonical

Root: `qa-evidence/R03C-CI/canonical/`.

| File | Bytes | SHA-256 |
|---|---:|---|
| `browser-qa-chrome.json` | 41,561 | `f233462a2c98eb9cb134cb2b1cd8498e7c799c0badc36533e692bb819215ed5d` |
| `browser-qa-edge.json` | 41,563 | `2c0e7bcd914999ea21883c38d935fc85c2186399d7526557a7870c444e5656c7` |
| `chrome-desktop-1280x800.png` | 47,857 | `105df94b207a2532d136f677329f1549d74a8859fa597d303a7bb04100d8c4bc` |
| `chrome-mobile-390x844.png` | 38,164 | `309750f099bbd48d31d0da525894a88b5faa610b426b3f78f5d74e74ea56042b` |
| `chrome-mobile-nav-open-390x844.png` | 26,257 | `2d9de3577c1a9f5dec74f1c8ba5686f2036a1bbe279a26b3c0290b0d9d0da036` |
| `edge-desktop-1280x800.png` | 47,857 | `105df94b207a2532d136f677329f1549d74a8859fa597d303a7bb04100d8c4bc` |
| `edge-mobile-390x844.png` | 38,164 | `309750f099bbd48d31d0da525894a88b5faa610b426b3f78f5d74e74ea56042b` |
| `edge-mobile-nav-open-390x844.png` | 26,257 | `2d9de3577c1a9f5dec74f1c8ba5686f2036a1bbe279a26b3c0290b0d9d0da036` |
| `content-verification.json` | 1,048 | `872f9854882c168c8f4fea5c1ba09b869dc615d28f72b276aa2a4d15f28d525b` |
| `contrast-verification.json` | 10,203 | `781ae999bd9fc2172d1021a9d78df52f9da2693b289eae0df422c95fd2b6fbad` |
| `formal-validation-attempt.txt` | 2,545 | `22998ed897f971ee4c0bff8cdb1c2022d6fa8ba9295708d651f4c86e78256c8c` |

## 8. QA evidence — isolated staging

Root: `qa-evidence/R03C-CI/staging/`. Retained to show the approved implementation passed before the
canonical files were replaced.

| File | Bytes | SHA-256 |
|---|---:|---|
| `browser-qa-chrome.json` | 41,555 | `0e8768c2da30dfedee2a54320c2113664ecadb983567224941b55bbf738cb577` |
| `browser-qa-edge.json` | 41,557 | `e79d7a9ec8076b0b9e1f4cd976f3c9b09f30b4ce39a3a113b3bc9a2a6bfbd45c` |
| `chrome-desktop-1280x800.png` | 47,857 | `105df94b207a2532d136f677329f1549d74a8859fa597d303a7bb04100d8c4bc` |
| `chrome-mobile-390x844.png` | 38,164 | `309750f099bbd48d31d0da525894a88b5faa610b426b3f78f5d74e74ea56042b` |
| `chrome-mobile-nav-open-390x844.png` | 26,257 | `2d9de3577c1a9f5dec74f1c8ba5686f2036a1bbe279a26b3c0290b0d9d0da036` |
| `edge-desktop-1280x800.png` | 47,857 | `105df94b207a2532d136f677329f1549d74a8859fa597d303a7bb04100d8c4bc` |
| `edge-mobile-390x844.png` | 38,164 | `309750f099bbd48d31d0da525894a88b5faa610b426b3f78f5d74e74ea56042b` |
| `edge-mobile-nav-open-390x844.png` | 26,257 | `2d9de3577c1a9f5dec74f1c8ba5686f2036a1bbe279a26b3c0290b0d9d0da036` |
| `contrast-verification.json` | 10,193 | `b9cbb56ddf08d37c56eec8bbc668ab9ebe560ead9482dda1e6c016a165c3c10a` |

## 9. Owner-review documents

| File | Bytes | SHA-256 |
|---|---:|---|
| `OWNER_AUTHORIZATION_RECORD.md` | 5,644 | `0aa78124e1313a4d0070625027eca1baa6821af7e20359c814c50ea554ed0ef3` |
| `PHASE_R03C_CI_QA_REPORT.md` | 12,226 | `3ce0b23920bc011d5acd7597b8ebb03da98d1daff39f9ff423630030a86d935c` |
| `PHASE_R03C_CI_IMPLEMENTATION_REPORT.md` | 14,393 | `c8f8d52374722b0947c81bc2a518cea6d625933a4c1d95a529310f5091a584e5` |

This manifest cannot include its own final hash without changing itself. Its hash was computed after
sealing and is reported in the phase completion message.

## 10. Environment and tooling

| Tool | Version |
|---|---|
| Windows | Microsoft Windows NT 10.0.26300.0 |
| Python | 3.13.17 |
| Node.js | 24.21.0 |
| Chrome | 158.0.8127.108 |
| Edge | 158.0.4370.61 |
| Nu Html Checker | NetBeans 21 `validator.jar`; run blocked by missing Jetty AJAX class |
| Loopback port | 8765 |
| CDP ports | 9333 (Chrome), 9334 (Edge) |

No tool was downloaded or installed. Temporary harness and checker scripts lived under
`%TEMP%\opencode\` and were not added to the repository.

## 11. Reproduction reference

Content and hash checks can be repeated against the canonical directory. Browser QA requires a
local static server bound to `127.0.0.1` and an already-installed Chrome/Edge with CDP access:

```powershell
Set-Location C:\Project\TUNTAS\website
python -m http.server 8765 --bind 127.0.0.1
node --check assets/js/main.js
```

Recompute hashes with:

```powershell
Get-FileHash -Algorithm SHA256 website\index.html, website\README.md,
  website\assets\css\styles.css, website\assets\js\main.js,
  website\assets\favicon.svg, website\assets\og-image.png
```

No reproduction step may bind to a non-loopback interface, publish, deploy, synchronize the mirror,
or write to Git.

## 12. Integrity statement

- No `.env`, credential, token, secret, or provider configuration was read or modified.
- No Android, Gradle, backend, database, Alembic, Room, API, or JWT file was modified.
- No file outside `website/` and this phase package was modified after the backup cutoff.
- No release mirror or approved preview reference file was modified.
- No Git state was changed.
- No external network service, host, or publication surface was contacted or changed.
- The formal HTML/CSS validation blocker is recorded honestly and was not bypassed by installing a
  dependency.
