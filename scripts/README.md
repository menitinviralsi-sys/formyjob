# Scripts Workspace

This directory contains approved local verification utilities. None of these scripts are required
for a normal build or for the application repository import.

- `Invoke-SyncRuntimeHarnessPreflight.ps1` — fail-closed entry point for the dedicated sync-runtime
  harness physical-device preflight.
- `PhysicalPreflight.Common.ps1` — shared device identity, evidence, redaction, and safety helpers.
- `run-physical-sync-preflight.ps1` — explicitly targeted physical-device sync preflight runner.
- `SyncRuntimeHarnessPreflight.Common.ps1` — harness-only build, identity, and evidence helpers.
- `tests/` — PowerShell static gate tests for the runners and isolation helpers.

The runners can install test artifacts or contact a device when explicitly authorized. They are not
part of an ordinary repository upload check. Do not run them without the approvals and isolation
gates recorded in the Phase 02D.5-A reports.

Secrets, raw device serials, APKs, logs, and evidence output must not be committed.
