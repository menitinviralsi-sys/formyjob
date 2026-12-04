# GitHub Desktop Import Procedure

**Target repository:** `https://github.com/menitinviralsi-sys/tuntas`  
**Source package:** `C:\Project\TUNTAS\github-source-release`  
**Status:** procedure prepared; no commit or push was performed by the repository-preparation task.

This procedure imports the curated application source into the **existing private repository**. It
does not create a replacement repository, rewrite history, change visibility, or force-push. The
separate landing page repository is not involved.

## Preconditions

- GitHub Desktop is installed and signed in to an account with access to the private repository.
- The target repository is confirmed as private. Do not change its visibility as part of this
  procedure.
- The source package exists and its verification passes.
- No local folder named `github-source-release` is opened as a Git repository. The package contains
  source files but no `.git` metadata.
- The owner has approved inserting the application source and the intended commit.

## 1. Clone the existing repository

1. Open GitHub Desktop.
2. Choose **File → Clone repository**.
3. Select the **URL** tab and enter:
   `https://github.com/menitinviralsi-sys/tuntas`
4. Choose a destination outside the source package, for example:
   `C:\Project\TUNTAS-private-clone`
5. Click **Clone**. Keep branch `main` if that is the repository's default branch.
6. Confirm the cloned folder contains `.git`, the current remote `README.md`, and the remote history.
   Do not choose **File → New repository** and do not initialize the source package as a new
   repository.

If the default branch is not `main`, use the actual default branch and record it in the commit
report. Do not rename or force the branch unless the owner explicitly approves.

## 2. Inspect the remote README before replacement

The curated package contains the canonical project `README.md`. The existing remote README is
expected to be a placeholder. Review it first:

1. Open the clone's current `README.md` and note anything the owner wants retained.
2. The package README is intended to replace that placeholder while normal Git history preserves
   the old version. If specific text must remain, copy it into the package README or a clearly named
   documentation file before committing.
3. Do not delete the repository or its history to achieve the replacement.

## 3. Copy the package contents

Copy the **contents** of `C:\Project\TUNTAS\github-source-release` into the clone. Do not copy the
`github-source-release` folder itself, or the repository will contain an extra nesting level.

Using File Explorer:

1. Open `C:\Project\TUNTAS\github-source-release`.
2. Select all contents, including hidden files such as `.gitignore` and `.github`.
3. Copy them into `C:\Project\TUNTAS-private-clone`.
4. When prompted, merge folders and replace files as intended.

Using PowerShell, with the paths adjusted only if the owner chose a different clone location:

```powershell
$source = "C:\Project\TUNTAS\github-source-release"
$target = "C:\Project\TUNTAS-private-clone"
Get-ChildItem -LiteralPath $source -Force | Copy-Item -Destination $target -Recurse -Force
```

Do not copy any `.git` directory from the source package. The package does not contain one.

## 4. Review the change set before committing

Return to GitHub Desktop and review the **Changes** tab. Confirm:

- `README.md` reflects the canonical project documentation.
- `AGENTS.md`, `.gitignore`, `android/`, `backend/`, `docs/`, `scripts/`, `database/`, and `.github/`
  are present at the expected root.
- No `github-source-release/` folder is nested inside the clone.
- No `.env`, `.env.test.local`, `local.properties`, `.venv`, `__pycache__`, `.gradle`, `build/`,
  `dist/`, APK, keystore, certificate, database dump, raw evidence log, `website/`, or
  `github-pages-release/` is listed.
- The repository's remote README history is still available in GitHub Desktop's **History** tab.
- There are no unintended deletions outside the expected README replacement.

If an unexpected file appears, stop and remove it from the clone before committing. Do not commit a
secret and then try to remove it in a later commit.

## 5. Commit

Use a clear commit message, for example:

```text
Add canonical TUNTAS application source
```

Review the diff once more, then click **Commit to main** (or the confirmed default branch). This is a
normal commit on top of the existing remote history. Do not use **force push**, **reset**, or
**rebase** to replace the remote.

If the owner has not yet approved the push, stop here. The commit can remain local until approval.

## 6. Push and verify

After explicit approval:

1. Click **Push origin** in GitHub Desktop. This is a normal fast-forward push.
2. If GitHub rejects the push because the remote changed, click **Pull origin** (or fetch and review),
   resolve the README/source difference, commit the merge, and push again. Never force-push.
3. Open the repository in a browser and verify:
   - the repository is still **private**,
   - the default branch is correct,
   - `README.md` and the expected root tree are visible,
   - no secret, environment file, build output, APK, or raw evidence is present,
   - the prior README remains in History.
4. Do not deploy Render, run a remote migration, change Supabase, change Resend, or modify the
   landing-page repository as part of this source import.

## Failure handling

- **Source package opened as a new repository:** close it, delete only that incorrect local
  repository, and return to the clone step above.
- **Wrong target branch:** stop before committing and switch to the owner-confirmed branch.
- **Unrelated remote changes:** pull and review; do not discard or force them.
- **Secret detected:** stop, revoke/rotate the affected credential outside this workspace, remove the
  file from the clone, and re-run the package verification. Never assume deleting a file from the
  latest commit removes it from Git history.
- **Push rejected:** resolve by normal pull/merge. Do not use force push.

## What this procedure does not do

- It does not create a GitHub repository.
- It does not change repository visibility.
- It does not combine the landing page with the application source.
- It does not run an Alembic migration or deploy a cloud service.
- It does not create or read production credentials.
