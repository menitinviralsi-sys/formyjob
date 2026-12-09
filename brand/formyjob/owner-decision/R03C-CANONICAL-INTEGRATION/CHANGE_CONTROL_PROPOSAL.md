# Change-Control Proposal — Canonical Website Integration

| Field | Value |
|---|---|
| Project | FormyJob |
| Document date | 2026-12-08 |
| Status | **PROPOSED — PENDING OWNER APPROVAL** |
| Mode | Documentation and read-only inspection |
| Git changes made by this proposal | **NONE** |
| Secrets inspected | **NONE — values not read or printed** |
| Implementation authorized | **NO** |

> This proposal evaluates change-control methods. It does not initialize Git, stage, commit, create a
> branch, configure a remote, push, or modify `.gitignore`. No secret value was inspected to prepare
> it.

## 1. Verified current state

Read-only inspection on 2026-12-08 found:

| Item | State |
|---|---|
| Branch | `main` |
| Project commits | **NONE** — `HEAD` is unborn |
| Remotes | **NONE** |
| Staged files | **NONE** |
| Tracked files | **NONE** |
| Working tree | All project files untracked |
| Project Git writes performed | **NONE** |

Host-managed `refs/agents/...` checkpoint refs exist from the agent harness. For this session, fourteen
such refs were observed. They are not commits on `main`, are outside project history, and are not
project Git writes.

The practical consequence is that there is no committed baseline to diff against and no Git-based
rollback for a canonical website edit. A backup and hash manifest are therefore mandatory before any
implementation.

## 2. Risk statement

Without change control, a canonical integration edit could:

- overwrite the only copy of the TUNTAS page with no verified restore;
- accidentally include `.env`, credentials, signing material, provider configuration, or build output
  in a future commit;
- mix website, Android, backend, and documentation changes in one unreviewable set;
- make mirror divergence or an unauthorized publication harder to detect;
- create a false impression that a local commit is publication approval.

## 3. Options evaluated

### Option 1 — Local baseline commit

**PROPOSED — PENDING OWNER APPROVAL**

Create an initial local commit of the reviewed project baseline on `main`, with no remote.

| Aspect | Assessment |
|---|---|
| Pros | Provides a diff baseline; enables Git-based restore; supports a real worktree |
| Cons | Requires a full secret-safety review first; a broad initial commit can capture unintended files; creates a durable history that must be correct |
| Prerequisites | Explicit owner approval; allowlist; secret scan without printing values; build-output exclusion; confirmation that no remote/push is implied |
| Recommendation | **Conditionally acceptable after backup and secret review** — not the first step |

A local commit is not publication, deployment, or mirror synchronization. It must not be described as
any of those. It does not authorize a remote.

### Option 2 — Scoped verified backup and hash manifests

**PROPOSED — PENDING OWNER APPROVAL**

Create a dated backup of the files that may change, plus a SHA-256 manifest of protected and
to-be-changed files, stored outside the canonical source tree.

| Aspect | Assessment |
|---|---|
| Pros | Works without Git history; byte-level restore verification; low risk; can be done before any edit |
| Cons | Manual discipline; backup location and retention must be controlled; not a substitute for version history |
| Prerequisites | Owner-approved backup location; manifest scope; restore test; no secrets in the backup manifest |
| Recommendation | **Required first step** |

The existing R03C.3/R03C.4 backup evidence is a precedent, but it covers the prior local-preview
scope. A new backup must cover the exact canonical files proposed for change.

### Option 3 — Isolated working copy with reproducible restore

**PROPOSED — PENDING OWNER APPROVAL**

Copy the canonical source to an isolated working directory, perform the proposed edit there, verify
it, and only then apply an approved diff to `website/`.

| Aspect | Assessment |
|---|---|
| Pros | Canonical source remains untouched during experimentation; easy discard; supports owner review of a clean diff |
| Cons | Copy can drift from canonical; must verify the copy source hash; applying back requires a controlled step |
| Prerequisites | Source hash manifest; isolated directory outside the canonical target; discard/restore procedure; final apply authorization |
| Recommendation | **Required for implementation** |

Because there is no commit, a Git `worktree` is not currently possible. A filesystem copy is the
practical isolated working copy until a baseline commit exists.

## 4. Recommended sequence

**PROPOSED — PENDING OWNER APPROVAL**

| Step | Action | Git write? | Authorization |
|---|---|---|---|
| 0 | Keep current state unchanged; maintain read-only hash manifests | No | Current package |
| 1 | Record the owner decision and approved phase identity | No | Owner decision |
| 2 | Create a dated verified backup of the exact canonical files | No | Owner approval of this method |
| 3 | Generate SHA-256 manifests for protected and target files | No | Same |
| 4 | Prove restore by copying back to a scratch location and comparing hashes | No | Same |
| 5 | Create an isolated working copy from the verified source | No | Same |
| 6 | Implement and QA only in the isolated copy | No | **Separate implementation authorization** |
| 7 | Present the diff and evidence to the owner | No | Within implementation authorization |
| 8 | Apply the approved diff to `website/` with pre/post hashes | No | Explicit apply authorization |
| 9 | Optionally create a local baseline/commit | **Yes — separate approval** | Separate owner approval |
| 10 | Configure a remote or push | **Yes — separate approval** | **NOT PROPOSED HERE** |

Steps 1–8 do not require Git. Step 9 is optional and must not be bundled into implementation approval.
Step 10 is outside this proposal entirely.

## 5. Secret and sensitive-file protection

No secret value may be read, printed, copied into documentation, or committed. Protection is by path
and pattern, not by inspecting contents.

### 5.1 Proposed deny list

The following must never be staged or committed:

| Category | Patterns/examples |
|---|---|
| Environment files | `.env`, `.env.*`, `*.env` (except explicitly reviewed examples with no values) |
| Credentials | `credentials*`, `secrets*`, `*secret*.json`, service-account JSON |
| Signing material | `*.jks`, `*.keystore`, `*.p12`, `*.pfx`, `*.pem`, `*.key`, `*.crt` (private keys) |
| Local config | `local.properties`, `.gradle/`, IDE local settings containing paths or tokens |
| Build outputs | `build/`, `dist/`, `out/`, `*.apk`, `*.aab`, generated caches |
| Dependencies | `node_modules/`, virtual environments, package caches |
| Databases/backups | `*.db`, `*.sqlite`, dumps, backup archives containing private data |
| Logs/temp | `*.log`, crash dumps, temporary exports |
| Provider config | Any file containing dashboard tokens, DNS credentials, or deployment secrets |

### 5.2 Proposed allowlist approach

For a future baseline commit, stage by explicit path allowlist (source, documentation, approved
assets), never by blanket `git add .`. Before any commit:

1. review `git status --porcelain` for unexpected paths;
2. review `git diff --cached --name-only` and confirm every path is intended;
3. run a secret-pattern scan that reports only file paths and rule names, never matched values;
4. confirm no build output, backup archive, `.env`, signing material, or provider config is staged;
5. record the approved file count and hash manifest.

If a secret is suspected in a path, stop and request owner direction. Do not open the file to
“check.”

### 5.3 Backup handling

- Store backups outside the repository and outside any directory that could be committed.
- Do not include live `.env` or credential files in a backup intended for documentation evidence.
- Hash manifests may list paths and hashes; they must not list secret values.
- Restrict backup access to the owner/operator.

## 6. Restore procedure

**PROPOSED — PENDING OWNER APPROVAL**

1. Record SHA-256 for every protected and target file before the edit.
2. Confirm the backup copy matches those hashes.
3. Perform the edit only in the isolated working copy.
4. If the edit is rejected or QA fails, discard the isolated copy.
5. Restore `website/` from the verified backup if any canonical write occurred.
6. Recompute hashes and compare to the pre-edit manifest.
7. Report any mismatch; do not declare restoration complete without a full match.

A restore is complete only when every protected file matches byte-for-byte.

## 7. What this proposal does not authorize

- Git initialization, staging, commit, branch creation, or remote configuration.
- Push, pull request, release, or deployment.
- Editing `.gitignore` or any repository file as part of this preparation.
- Reading, copying, or printing secret values.
- Adding, removing, or rotating credentials.
- Changing `website/`, `github-pages-release/`, Android, backend, database, or provider state.
- Publication or mirror synchronization.

## 8. Acceptance criteria for the change-control method

Before implementation may begin, the owner-approved method must demonstrate:

- [ ] A dated backup exists for the exact canonical files.
- [ ] A SHA-256 manifest exists for protected and target files.
- [ ] A restore test passed byte-for-byte.
- [ ] An isolated working copy exists and matches the verified source.
- [ ] The deny list and allowlist review are documented.
- [ ] No secret value was read, printed, or copied into evidence.
- [ ] The owner has approved the method and any optional baseline commit separately.
- [ ] No remote, push, deployment, or publication is implied.

## 9. Recommendation

Adopt **Option 2 + Option 3 first**, then consider **Option 1** as a separate, later decision:

1. verified backup and hash manifest;
2. isolated working copy with restore proof;
3. optional local baseline commit only after secret-safety review and explicit approval;
4. no remote or push in this phase.

This gives rollback and reviewability without turning a documentation package into a Git write.

## 10. References

- [Decision document](CANONICAL_INTEGRATION_DECISION.md)
- [Proposed phase charter](PROPOSED_PHASE_CHARTER.md)
- [Dependency and gate matrix](DEPENDENCY_AND_GATE_MATRIX.md)
- [Owner approval checklist](OWNER_APPROVAL_CHECKLIST.md)
- [R03C.3 implementation report](../../PHASE_R03C_3_IMPLEMENTATION_REPORT.md)
- [R03C.4 owner acceptance](../../PHASE_R03C4_OWNER_ACCEPTANCE_AND_MILESTONE_CLOSURE.md)
