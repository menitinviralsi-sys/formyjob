# Phase 02D.5-A.4-R1 — Focused Preflight Recovery

**Verdict: BLOCKED — NOT PASS**

Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**. A.1, A.2, A.4, and A.4-R1
remain blocked. The A.3 harness and the A.4-R1 test-only directory fix are implemented and
compiled, but the isolation preflight method did not run. Phase 02D.5-B and Phase 02D.6 have
not started.

## Scope and source audit

This recovery was limited to the instrumentation database-directory fix, diagnosis of the
managed APK-install failure, and one final forced preflight execution. No production sync logic,
backend/API, Room schema/migration, or A-I scenario was changed or run.

Audited the test-only fixtures and the preflight class:

- `SyncRuntimeDatabaseFixture` verifies that the instrumentation context is
  `<targetPackage>.test`, obtains only the `tuntas_sync_runtime_test` path, creates its parent
  directory when absent, and verifies both `exists()` and `isDirectory()` before constructing
  Room. Directory failures throw an explicit exception. There is no fallback to
  `tuntas_local_cache`; cleanup closes and deletes only the named test database.
- The preflight asserts the directory exists before opening the database. Its class has one
  `@Test` method: `verifiesIsolationBoundariesWithoutRunningWork`.
- The session fixture uses `sync_runtime_test_session` and synthetic token prefixes. The
  preflight source does not reference `TokenVault` or `EncryptedSharedPreferences`.
- The test HTTP harness binds to `127.0.0.1`; its Retrofit base URL is supplied by the harness,
  not `BuildConfig.API_BASE_URL`.
- The test method is written to assert the test database, package identities, fixture session,
  WorkerFactory database-name acceptance/rejection, loopback URL, empty request count, and
  unchanged test outbox. These assertions are source-level only in this recovery; they did not
  execute.

No runtime assertion established that the test Room database or preferences were created,
that MockWebServer started, or that its request count/outbox were zero. No test-generated
request reached either the local harness or a backend because the test APK installation failed
before instrumentation started. This is not a substitute for the missing runtime assertions.

## Managed-device selection and execution

The configured device is Gradle Managed Device `tuntasManagedRuntime021A1` (Pixel 2, API 37,
Google system image). The final dry-run reported the exact runner filter:

`id.mfahmifauzy.tuntas.data.sync.SyncRuntimeIsolationPreflightInstrumentedTest`

Its graph contained `:app:tuntasManagedRuntime021A1Setup` and
`:app:tuntasManagedRuntime021A1DebugAndroidTest`, with no connected-device task. The instrumentation
class contains only the one preflight method; A-I remains in a separate test class and was not
selected.

The first post-fix log shows managed-device attachment retries (`DeviceNotFoundException`), then
`PackageManager is ready`, followed by the test runner's attempt to install `app-debug.apk`.
Installation failed with:

`cmd: Failure calling service package: Broken pipe (32)`

The single ordinary repeat invocation was not a runtime attempt: Gradle marked the managed
instrumentation task `UP-TO-DATE`. It was rerun once with `--rerun-tasks`; this forced run again
selected the named managed device and exact class filter, then failed at the same APK installation
step. Gradle reported `BUILD SUCCESSFUL` and exit code 0 despite the runner failure. The generated
HTML summary reports **0 tests, 0 failures, 0 skipped**; there is no R1 XML test result. The
zero-test HTML is preserved as
`managed-preflight-attempt-02.html` (raw evidence excluded from repository).

The `cleanManagedDevices` task was inspected but not run. The managed test task itself performs
the configured device setup; no evidence established stale device data, so no cleanup was
justified. After the failed run, a read-only ADB query explicitly targeted `emulator-5554` and
returned `device not found`. The saved Gradle log also shows Gradle's ADB helper discovering a
connected serial identified as TECNO KM7 in earlier project evidence. The test-worker arguments
selected only `emulator-5554`; no evidence shows APK installation or instrumentation targeting
TECNO during this R1 run. No manual physical-device ADB command, wipe, or reset was performed in
R1. Therefore the earlier wording that “no device enumeration” occurred was inaccurate.

The verbose R1 log records `sys.boot_completed=1`, that the managed emulator finished booting,
and that PackageManager was ready before the installation failure. No runtime API-level property
query was captured.

## Failure diagnosis

The confirmed failure is at the streamed APK-install call from
`AdbApkInstaller.installApk`, where the Android `package` service pipe returned `Broken pipe (32)`.
The earlier R1 log contains managed-device attachment retries before a later
`PackageManager is ready` message. The forced attempt also reports the package-service broken
pipe and no `test-result.pb`.

At the time of R1, the logs did **not** establish why the service pipe broke. They do not show an explicit
`INSTALL_FAILED_*`, storage exhaustion, install timeout, package-manager-not-ready message at
the point of failure, or a confirmed ADB transport disconnect during installation. The earlier
attachment retries are real evidence of delayed device attachment, but do not establish that
they caused the later package-service failure. The recorded runner argument
`install-timeout-ms=0` and the reported broken-pipe exception do not indicate a timeout failure.
The managed emulator was unavailable to the
read-only ADB check after Gradle ended the task. Root cause below the package-service pipe error
therefore remains **undetermined**; no more runtime attempts were made.

A subsequent read-only forensic review found a `system_server` process exit and Binder/service
failures shortly before the install error. This makes guest framework/package-service loss a
probable immediate mechanism, but does not establish why `system_server` exited or prove that
the same mechanism caused every repeated failure. See
[`PHASE_02D_5A_4R2_MANAGED_DEVICE_FORENSIC_AUDIT.md`](./PHASE_02D_5A_4R2_MANAGED_DEVICE_FORENSIC_AUDIT.md).

## Commands and outcomes

All Gradle commands were run from `C:\Project\TUNTAS\android` with JDK 24. Commands below omit
only PowerShell environment setup and log redirection where stated.

The post-fix attempt preceding this continuation is retained as
`managed-preflight-attempt-01.log`; its task and both required Gradle properties are known, but
the original PowerShell invocation line was not preserved in the carried-forward record. No
additional flags for that attempt are inferred here. The exact commands for the dry-run, cached
invocation, and forced final run below were recorded directly.

The task-list query was piped through this filter:

```powershell
.\gradlew.bat :app:tasks --all --no-configuration-cache --console=plain | Select-String -Pattern 'managedDevice|ManagedDevice|Managed Devices|cleanManaged|tuntasManagedRuntime021A1'
```

| Command | Outcome |
|---|---|
| `.\gradlew.bat :app:help --task cleanManagedDevices --no-configuration-cache --console=plain` | Task help only; the cleanup task was not executed. |
| `$adb = 'C:\Users\<local-user>\AppData\Local\Android\Sdk\platform-tools\adb.exe'; $serial = 'emulator-5554'; & $adb -s $serial get-state` | Read-only, explicitly targeted the managed-run serial from Gradle logs; returned `device 'emulator-5554' not found`. No other device was queried. |
| `.\gradlew.bat :app:tuntasManagedRuntime021A1DebugAndroidTest -PincludeSyncRuntimeAcceptance=true -PruntimeIsolationPreflightOnly=true --dry-run --no-configuration-cache --console=plain` | `BUILD SUCCESSFUL`; exact class filter and managed-device task path present; no connected-device task. |
| `.\gradlew.bat :app:tuntasManagedRuntime021A1DebugAndroidTest -PincludeSyncRuntimeAcceptance=true -PruntimeIsolationPreflightOnly=true --no-configuration-cache --console=plain` | Gradle marked the managed Android test task `UP-TO-DATE`; no instrumentation ran. |
| `.\gradlew.bat :app:tuntasManagedRuntime021A1DebugAndroidTest -PincludeSyncRuntimeAcceptance=true -PruntimeIsolationPreflightOnly=true --rerun-tasks --no-configuration-cache --console=plain` | Forced the final managed run. The runner failed installing the app APK with `Failure calling service package: Broken pipe (32)`. No XML; HTML summary: 0 tests. Gradle exit code 0 is not a test pass. |

The preceding post-fix attempt is recorded in
`managed-preflight-attempt-01.log` (raw evidence excluded from repository).
The dry-run, cached invocation, and forced-run output are retained alongside it:
`managed-preflight-attempt-02-dry-run.log` (raw evidence excluded from repository),
`managed-preflight-attempt-02.log` (raw evidence excluded from repository),
and
`managed-preflight-attempt-02-forced.log` (raw evidence excluded from repository).

## Results by evidence category

| Category | Result |
|---|---|
| IMPLEMENTED | Test-only instrumentation database directory creation/validation and preflight assertions are present. |
| COMPILED | The forced Gradle run compiled and packaged the debug app and Android-test APKs. |
| EXECUTED | Gradle selected the managed-device runner and attempted APK installation. The preflight test method itself did not execute. |
| VERIFIED | Dry-run task selection and exact class filter; no connected-device task; the generated HTML summary has 0 tests. |
| BLOCKED | APK installation fails at the Android `package` service pipe; underlying cause is undetermined. |
| NOT TESTED | Runtime Room creation/cleanup, session/preferences isolation, WorkerFactory accept/reject, loopback bind and request count, outbox immutability, boot-completion property, all A-I cases, WorkManager behavior, HTTP/backend idempotency, and regression suites. |

The previous A.4 XML (one failed test before the directory fix) is historical evidence only and
is not an R1 result. No XML was generated by either post-fix R1 runner attempt.

## APK hashes

The forced run rebuilt both APKs:

| APK | Size | Last write (UTC) | SHA-256 |
|---|---:|---|---|
| `android/app/build/outputs/apk/debug/app-debug.apk` | 9,065,901 bytes | 2026-12-02 15:56:42 | `BB991098B5D058A91D47495C6781D84E4B5EC7D0D027DA97610CE7BF9ACE352D` |
| `android/app/build/outputs/apk/androidTest/debug/app-debug-androidTest.apk` | 923,839 bytes | 2026-12-02 15:56:45 | `67D9E244E8C37FFE1A2A834E5537BA71DDD61CC6539A4629F69E7BD8A4BE155A` |

## Files and remaining risks

R1 source changes are limited to:

- `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/data/sync/SyncRuntimeDatabaseFixture.java`
- `android/app/src/androidTest/java/id/mfahmifauzy/tuntas/data/sync/SyncRuntimeIsolationPreflightInstrumentedTest.java`

This report, the status/roadmap/final-report updates, and retained log/HTML evidence are the
documentation artifacts for this recovery. No production source, API, database schema, migration,
or main-app session was accessed or changed. The R1 Gradle process did enumerate the connected
TECNO serial, but the recorded worker target remained `emulator-5554`; no physical-app data
read/write or APK installation on TECNO is evidenced by the R1 logs. This R1 statement does not
supersede the separate A.2 report of an earlier connected-test run on TECNO, for which unchanged
app data could not be certified.

The package-service install failure and the absence of an R1 XML/runtime assertion set prevent
the required isolation claims. **A.4-R1 is BLOCKED — NOT PASS.** Phase 02D.5-A cannot be marked
PASS. Stop here; do not run A-I, start Phase 02D.5-B, or start Phase 02D.6.
