# Phase 02D.5-A — ADB Isolation & Managed Emulator Readiness

**Verdict: PREPARATION COMPLETE**  
**ADB isolation method: RECOMMENDED**  
**Readiness decision: READY FOR APPROVAL of a future isolated diagnostic run only**  
**Runtime retry: NOT PERFORMED**

Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**. Phase 02D.5-B and Phase 02D.6
remain **NOT STARTED**.

## Scope and safety

This work inspected project documentation, Gradle configuration, saved A.4/R1 evidence, and
Android SDK package metadata. No ADB, Gradle, emulator, APK-install, or runtime-test command was
executed. No physical device was accessed. No production source, session, API, backend, Room
schema/migration, or build configuration was changed.

Commands in this report are **prepared for a separately approved future attempt**. They were not
executed as part of this preparation. A preparation verdict does not certify that the current
host has no connected device or sufficient available memory. The retry remains **NOT READY TO
RUN** until the checklist below is executed and passes.

## Configuration audit

| Area | Finding |
|---|---|
| Android project | Canonical project is `android/`, module `:app`. |
| Managed device | `android/app/build.gradle.kts` declares local managed device `tuntasManagedRuntime021A1`, Pixel 2, API 37, Google system image. |
| Test filter | `-PruntimeIsolationPreflightOnly=true` sets the instrumentation class to `id.mfahmifauzy.tuntas.data.sync.SyncRuntimeIsolationPreflightInstrumentedTest`; the property requires `-PincludeSyncRuntimeAcceptance=true`. |
| Prior worker selection | The R1 worker arguments selected `emulator-5554` and that preflight class. This is evidence for that invocation only, not a permanent guard against other ADB-visible devices. |
| Connected-test routes | No explicit connected Android test invocation was found in the scanned Gradle source files, `.github` workflows, or `scripts`. Gradle still exposes connected-test tasks, and the project has no task-level deny rule preventing a caller from invoking one. |
| Gradle/AGP | Wrapper 9.6.0; Android Gradle Plugin 9.4.1. Neither version is changed by this preparation. |
| Platform Tools | Installed SDK metadata reports platform-tools revision 37.0.1. The ADB executable's help/version was not invoked. |
| ADB server port | No ADB server-port setting appears in the inspected project Gradle configuration or `gradle.properties`. Whether this AGP invocation honors a separate ADB server port was not verified. |

Gradle Managed Device selection alone is therefore **not** a device-isolation guarantee. The R1
log demonstrates that Gradle's ADB helper can discover a connected physical serial while its
test worker selects the managed emulator.

## Recommended isolation method

### Primary control: make physical devices unavailable to ADB

Before any approved test:

1. Physically disconnect TECNO KM7 and every other physical Android device from USB.
2. Ensure wireless debugging is off and no physical device has an active wireless ADB
   connection. Do this through the device's normal settings; do not use ADB commands against a
   physical device.
3. Use a host/test session where no other user or process can reconnect a physical device during
   the run.
4. Run `adb devices -l` before the Gradle task. If any physical or unidentified device is listed,
   stop. If an emulator is already online, proceed only if it is independently verified as this
   exact managed AVD; do not query an unknown serial.
5. After the managed task brings up the AVD, verify the only online device is the managed
   `emulator-5554`. If another serial appears or the managed worker selects a different serial,
   stop; do not continue to a retry.

This is the lowest-risk approach because it removes the physical device from the ADB server's
discovery surface rather than relying on Gradle to ignore it. Do not use `adb kill-server`,
`adb disconnect`, or a connected test as an isolation shortcut.

### Separate ADB server assessment

A separate ADB server is **not required** when all physical devices are physically and
wirelessly disconnected and the device-list check is clean. It is not currently recommended as
the primary control:

- Platform-tools metadata confirms version 37.0.1, but the prohibited ADB help/version command
  was not run.
- No ADB-port option is configured in the project.
- The inspected Gradle configuration does not demonstrate that AGP's managed-device worker
  would use a non-default ADB server even if a separate server were started.

Accordingly, custom-server support through this Gradle toolchain remains **UNRESOLVED**. Do not
assume an environment variable or an ADB `-P` argument will also affect AGP's internally started
ADB client. If physical-device disconnection cannot be guaranteed, do not retry until this
integration is separately verified in a non-runtime preparation task.

### Connected-task containment

The only candidate runtime task remains:

`:app:tuntasManagedRuntime021A1DebugAndroidTest`

with `-PincludeSyncRuntimeAcceptance=true` and `-PruntimeIsolationPreflightOnly=true`.

Before an approved invocation, inspect its `--dry-run` output and require:

- `:app:tuntasManagedRuntime021A1Setup` and
  `:app:tuntasManagedRuntime021A1DebugAndroidTest` only for device setup/test;
- the exact preflight class filter printed in the output;
- no `connectedAndroidTest`, `connectedDebugAndroidTest`, `connectedCheck`, or other
  connected-device task;
- worker device serial `emulator-5554`.

Do not invoke Android Studio's connected-test action or any `connected*` task. The source
configuration selects a test class when the property is enabled; it does not prevent a different
Gradle task from being requested manually.

## Resource readiness

R1 recorded:

- Host available RAM: **7,930 MiB**.
- Emulator suggested minimum: **16,384 MiB** available host RAM.
- Guest Normal-zone free memory: **19,444 kB**, slightly below its reported **19,628 kB** low
  watermark.
- Guest swap free: about **2,996,572 kB** of **3,005,276 kB**.
- No OOM-kill record was found. The emulator's disk-space and hypervisor checks passed.

These are resource-pressure indicators, not proof that memory caused the `system_server` exit.
They do not change the R2 root-cause assessment: the immediate package-service failure is
probable framework loss; the initiating cause remains undetermined.

For a future attempt, use the emulator's own suggested **16,384 MiB available RAM** as the
readiness target. Reduce avoidable contention without changing project/emulator configuration:

- close unrelated memory-heavy applications gracefully;
- pause unrelated builds and, only if not in use, virtual machines or containers;
- avoid running parallel Gradle builds or other emulators;
- measure available and committed memory before setup and throughout the run;
- verify free disk on the SDK/AVD/project volumes and require the emulator's own disk check to
  pass.

Do not lower emulator RAM, change the AVD, alter system images, or change Gradle/AGP versions to
force a run. If available memory remains below the emulator recommendation, mark the environment
not ready rather than claiming resource adequacy or causation.

## Prepared diagnostic collection procedure

The following is a future procedure only. Start all host-side capture before launching Gradle;
the managed-device task itself will start the emulator. Use a restricted evidence directory,
keep raw logs local, and redact any sensitive values before sharing or committing evidence.
`logcat -b all` can contain application or system data; do not use a production account or copy
tokens, passwords, or credentials into the test.

### 1. Create a per-attempt evidence directory and record host UTC

```powershell
$evidenceRoot = 'C:\Project\TUNTAS\docs\reports\evidence\phase_02d_5a_adb_isolation'
$evidence = Join-Path $evidenceRoot ([DateTime]::UtcNow.ToString('yyyyMMddTHHmmssZ'))
New-Item -ItemType Directory -Path $evidence -Force | Out-Null
[DateTime]::UtcNow.ToString('o') | Set-Content -LiteralPath "$evidence\host-start-utc.txt"
$evidence | Set-Content -LiteralPath "$evidenceRoot\active-attempt-path.txt"
$evidence
$adb = 'C:\Users\<local-user>\AppData\Local\Android\Sdk\platform-tools\adb.exe'
```

### 2. Verify ADB visibility before the test

Run after physical USB disconnection and wireless-debugging isolation:

```powershell
& $adb devices -l | Tee-Object -FilePath "$evidence\adb-devices-before.txt"
```

Before the managed AVD starts, there must be no physical or unidentified online device. Any
physical serial is a stop condition; do not run `adb -s` against it. After the managed task starts
the AVD, the only online device must be `emulator-5554`. Preserve the full listing locally and
redact physical serials in any report.

### 3. Inspect the task graph and class filter

From `C:\Project\TUNTAS\android`:

```powershell
Set-Location 'C:\Project\TUNTAS\android'
.\gradlew.bat :app:tuntasManagedRuntime021A1DebugAndroidTest `
  -PincludeSyncRuntimeAcceptance=true `
  -PruntimeIsolationPreflightOnly=true `
  --dry-run --no-configuration-cache --console=plain `
  *> "$evidence\managed-task-dry-run.log"
```

This is a planned dry-run only. Require the exact class
`id.mfahmifauzy.tuntas.data.sync.SyncRuntimeIsolationPreflightInstrumentedTest` and no
connected-device task before proceeding. A dry-run is not runtime evidence.

### 4. Start the managed-emulator-only guest collector before Gradle

The collector must start before the managed-device task. It polls the host ADB device list; it
does not use `wait-for-device` and does not issue a device command until the exact managed serial
`emulator-5554` reports state `device`. `adb devices -l` only enumerates the ADB server's device
list. Every subsequent guest command is pinned with `-s emulator-5554`; the collector never
queries a physical serial. The separate pre-run device-list gate and physical/wireless
disconnection requirement still apply.

Run this in a dedicated PowerShell window before starting Gradle in another window. Each ADB
client call has an eight-second timeout; a timeout or nonzero exit is recorded and polling
continues. The explicit stop file lets the collector exit after Gradle returns, including when
the managed emulator never becomes ADB-ready.

```powershell
$ErrorActionPreference = 'Stop'
$evidence = Get-Content -LiteralPath 'C:\Project\TUNTAS\docs\reports\evidence\phase_02d_5a_adb_isolation\active-attempt-path.txt'
$adb = 'C:\Users\<local-user>\AppData\Local\Android\Sdk\platform-tools\adb.exe'
$serial = 'emulator-5554'
$stopFile = Join-Path $evidence 'collector.stop'
$script:adbCallIndex = 0
$firstSeen = $false
$bootCompleteObserved = $false
$packageManagerReadyObserved = $false
$logcatProcess = $null
$logcatIndex = 0
$nextAnchorUtc = [DateTime]::MinValue

function Invoke-AdbBounded {
    param([string]$Name, [string]$Arguments, [int]$TimeoutSeconds = 8)
    $script:adbCallIndex++
    $stamp = [DateTime]::UtcNow.ToString('o')
    $stdoutPath = Join-Path $evidence ("adb-call-{0:D5}.stdout.txt" -f $script:adbCallIndex)
    $stderrPath = Join-Path $evidence ("adb-call-{0:D5}.stderr.txt" -f $script:adbCallIndex)
    try {
        $process = Start-Process -FilePath $adb -ArgumentList $Arguments -PassThru `
            -WindowStyle Hidden -RedirectStandardOutput $stdoutPath `
            -RedirectStandardError $stderrPath
        if (-not $process.WaitForExit($TimeoutSeconds * 1000)) {
            Stop-Process -Id $process.Id -ErrorAction SilentlyContinue
            "$stamp`t$Name`tTIMEOUT after $TimeoutSeconds seconds`tArguments=$Arguments" |
                Add-Content -LiteralPath (Join-Path $evidence 'adb-collector-events.tsv')
            return [pscustomobject]@{ ExitCode = $null; Stdout = ''; Stderr = 'timeout'; TimedOut = $true }
        }
        $process.Refresh()
        $stdout = if (Test-Path -LiteralPath $stdoutPath) {
            Get-Content -LiteralPath $stdoutPath -Raw
        } else { '' }
        $stderr = if (Test-Path -LiteralPath $stderrPath) {
            Get-Content -LiteralPath $stderrPath -Raw
        } else { '' }
        "$stamp`t$Name`tExitCode=$($process.ExitCode)`tArguments=$Arguments" |
            Add-Content -LiteralPath (Join-Path $evidence 'adb-collector-events.tsv')
        return [pscustomobject]@{
            ExitCode = $process.ExitCode
            Stdout = [string]$stdout
            Stderr = [string]$stderr
            TimedOut = $false
        }
    } catch {
        "$stamp`t$Name`tCOLLECTOR_ERROR`t$($_.Exception.Message)" |
            Add-Content -LiteralPath (Join-Path $evidence 'collector-errors.txt')
        return [pscustomobject]@{ ExitCode = $null; Stdout = ''; Stderr = $_.Exception.Message; TimedOut = $true }
    }
}

try {
    while (-not (Test-Path -LiteralPath $stopFile)) {
        $devices = Invoke-AdbBounded -Name 'adb-devices' -Arguments 'devices -l'
        $managedOnline = $devices.ExitCode -eq 0 -and
            $devices.Stdout -match '(?m)^emulator-5554\s+device(?:\s|$)'

        if ($managedOnline) {
            if (-not $firstSeen) {
                $firstSeen = $true
                $utc = [DateTime]::UtcNow.ToString('o')
                "FirstManagedSerialSeenUtc=$utc`tSerial=$serial`tState=device" |
                    Add-Content -LiteralPath (Join-Path $evidence 'guest-readiness-events.tsv')
            }

            if ($null -ne $logcatProcess) {
                $logcatProcess.Refresh()
                if ($logcatProcess.HasExited) {
                    "LogcatExitUtc=$([DateTime]::UtcNow.ToString('o'))`tPID=$($logcatProcess.Id)`tExitCode=$($logcatProcess.ExitCode)" |
                        Add-Content -LiteralPath (Join-Path $evidence 'guest-readiness-events.tsv')
                    $logcatProcess = $null
                }
            }
            if ($null -eq $logcatProcess) {
                $logcatIndex++
                $logcatOut = Join-Path $evidence ("guest-logcat-{0:D2}-monotonic.txt" -f $logcatIndex)
                $logcatErr = Join-Path $evidence ("guest-logcat-{0:D2}-stderr.txt" -f $logcatIndex)
                $logcatProcess = Start-Process -FilePath $adb `
                    -ArgumentList "-s $serial logcat -b all -v monotonic" -PassThru `
                    -WindowStyle Hidden -RedirectStandardOutput $logcatOut `
                    -RedirectStandardError $logcatErr
                "LogcatStartUtc=$([DateTime]::UtcNow.ToString('o'))`tPID=$($logcatProcess.Id)`tStdout=$logcatOut`tStderr=$logcatErr" |
                    Add-Content -LiteralPath (Join-Path $evidence 'guest-readiness-events.tsv')
            }

            if ([DateTime]::UtcNow -ge $nextAnchorUtc) {
                $anchorUtc = [DateTime]::UtcNow.ToString('o')
                $uptime = Invoke-AdbBounded -Name 'guest-uptime' `
                    -Arguments "-s $serial shell cat /proc/uptime"
                "$anchorUtc`tExitCode=$($uptime.ExitCode)`tUptime=$($uptime.Stdout.Trim())`tStderr=$($uptime.Stderr.Trim())" |
                    Add-Content -LiteralPath (Join-Path $evidence 'host-guest-clock-map.tsv')

                if (-not $bootCompleteObserved) {
                    $boot = Invoke-AdbBounded -Name 'sys-boot-completed' `
                        -Arguments "-s $serial shell getprop sys.boot_completed"
                    if ($boot.ExitCode -eq 0 -and $boot.Stdout.Trim() -eq '1') {
                        $bootCompleteObserved = $true
                        "BootCompletedObservedUtc=$([DateTime]::UtcNow.ToString('o'))`tProperty=sys.boot_completed`tValue=1" |
                            Add-Content -LiteralPath (Join-Path $evidence 'guest-readiness-events.tsv')
                    }
                }

                if ($bootCompleteObserved -and -not $packageManagerReadyObserved) {
                    $pm = Invoke-AdbBounded -Name 'package-manager-probe' `
                        -Arguments "-s $serial shell pm path android"
                    if ($pm.ExitCode -eq 0 -and $pm.Stdout -match '(?m)^package:') {
                        $packageManagerReadyObserved = $true
                        "PackageManagerReadyObservedUtc=$([DateTime]::UtcNow.ToString('o'))`tProbe=pm path android`tResult=$($pm.Stdout.Trim())" |
                            Add-Content -LiteralPath (Join-Path $evidence 'guest-readiness-events.tsv')
                    }
                }
                $nextAnchorUtc = [DateTime]::UtcNow.AddSeconds(5)
            }
        }
        Start-Sleep -Seconds 2
    }
} catch {
    "$([DateTime]::UtcNow.ToString('o'))`t$($_.Exception.ToString())" |
        Add-Content -LiteralPath (Join-Path $evidence 'collector-errors.txt')
} finally {
    if (-not $firstSeen) {
        "GuestLogcatUnavailableUtc=$([DateTime]::UtcNow.ToString('o'))`tReason=emulator-5554 never reported ADB state device" |
            Add-Content -LiteralPath (Join-Path $evidence 'guest-readiness-events.tsv')
    }
    if (-not $bootCompleteObserved) {
        "BootCompletionNotObservedUtc=$([DateTime]::UtcNow.ToString('o'))" |
            Add-Content -LiteralPath (Join-Path $evidence 'guest-readiness-events.tsv')
    }
    if (-not $packageManagerReadyObserved) {
        "PackageManagerReadinessNotObservedUtc=$([DateTime]::UtcNow.ToString('o'))" |
            Add-Content -LiteralPath (Join-Path $evidence 'guest-readiness-events.tsv')
    }
    if ($null -ne $logcatProcess) {
        $logcatProcess.Refresh()
        if (-not $logcatProcess.HasExited) {
            Stop-Process -Id $logcatProcess.Id -ErrorAction SilentlyContinue
            $logcatProcess.WaitForExit(5000)
        }
        $logcatProcess.Refresh()
        $logcatExit = if ($logcatProcess.HasExited) {
            $logcatProcess.ExitCode
        } else { 'not-exited-after-stop-timeout' }
        "LogcatStoppedUtc=$([DateTime]::UtcNow.ToString('o'))`tPID=$($logcatProcess.Id)`tExitCode=$logcatExit" |
            Add-Content -LiteralPath (Join-Path $evidence 'guest-readiness-events.tsv')
    }
}
```

This collector records the first host UTC time that `emulator-5554` is observed in state
`device`, starts `logcat -b all -v monotonic` immediately, and separately captures its stdout and
stderr. It also records host UTC alongside `/proc/uptime`, the first observed
`sys.boot_completed=1`, and the first successful read-only `pm path android` probe. A missing
PackageManager-ready event is recorded as unavailable, not inferred from boot completion.

The first logcat record can only begin after ADB reports the emulator online. Do not claim that
pre-ADB or earliest boot logs were captured. If the managed task finishes without the serial ever
reaching state `device`, the collector records that guest logcat is unavailable. The host UTC /
guest uptime samples are correlation anchors; after a guest reboot, treat uptime as a new epoch.
Keep the emulator's monotonic logcat timestamps and kernel boot messages for ordering, and do
not use guest wall-clock time as the sole correlation source.

### 5. Capture host resources and emulator process lifecycle

First record memory counter availability and a disk snapshot:

```powershell
$evidence = Get-Content -LiteralPath 'C:\Project\TUNTAS\docs\reports\evidence\phase_02d_5a_adb_isolation\active-attempt-path.txt'
Get-Counter -ListSet Memory | Out-File "$evidence\memory-counter-set.txt"
Get-CimInstance Win32_LogicalDisk -Filter "DeviceID='C:'" |
  Select-Object DeviceID,FreeSpace,Size |
  Export-Csv -NoTypeInformation "$evidence\disk-start.csv"
```

In a separate window, sample memory every five seconds until the test completes:

```powershell
$evidence = Get-Content -LiteralPath 'C:\Project\TUNTAS\docs\reports\evidence\phase_02d_5a_adb_isolation\active-attempt-path.txt'
$stopFile = Join-Path $evidence 'collector.stop'
while (-not (Test-Path -LiteralPath $stopFile)) {
    try {
        $utc = [DateTime]::UtcNow.ToString('o')
        $sample = Get-Counter '\Memory\Available MBytes',
                               '\Memory\Committed Bytes',
                               '\Memory\Commit Limit'
        $values = $sample.CounterSamples |
          ForEach-Object { "$($_.Path)=$($_.CookedValue)" }
        "$utc`t$($values -join ';')" |
          Add-Content -LiteralPath "$evidence\host-memory.tsv"
    } catch {
        "$([DateTime]::UtcNow.ToString('o'))`t$($_.Exception.ToString())" |
          Add-Content -LiteralPath "$evidence\host-memory-errors.txt"
    }
    Start-Sleep -Seconds 5
}
```

If these counters are unavailable, record the error and use a separately reviewed Windows
performance-counter path; do not silently substitute an unmeasured resource claim.

Register process start/stop events before Gradle starts the managed emulator:

```powershell
$evidence = Get-Content -LiteralPath 'C:\Project\TUNTAS\docs\reports\evidence\phase_02d_5a_adb_isolation\active-attempt-path.txt'
Register-WmiEvent -Query "SELECT * FROM Win32_ProcessStartTrace WHERE ProcessName='emulator.exe'" `
  -SourceIdentifier 'tuntas-managed-emulator-start' | Out-Null
Register-WmiEvent -Query "SELECT * FROM Win32_ProcessStopTrace WHERE ProcessName='emulator.exe'" `
  -SourceIdentifier 'tuntas-managed-emulator-stop' | Out-Null
```

After the Gradle task, export the queued event records, including process ID and exit status,
then unregister the temporary event subscriptions:

```powershell
foreach ($source in @('tuntas-managed-emulator-start','tuntas-managed-emulator-stop')) {
    Get-Event -SourceIdentifier $source |
      ForEach-Object { $_.SourceEventArgs.NewEvent } |
      Export-Csv -NoTypeInformation -Append "$evidence\${source}.csv"
    Unregister-Event -SourceIdentifier $source
}
Get-CimInstance Win32_LogicalDisk -Filter "DeviceID='C:'" |
  Select-Object DeviceID,FreeSpace,Size |
  Export-Csv -NoTypeInformation "$evidence\disk-end.csv"
```

Correlate process IDs with the emulator PID in Gradle's captured output. The Gradle exit code
and emulator process exit status are separate values and must both be retained.

Capture availability is not uniform:

| Evidence | Collection guarantee / limitation |
|---|---|
| Host ADB device-list responses | The watcher records each bounded `adb devices -l` call's stdout, stderr, exit code or timeout. This enumeration does not send shell/logcat commands to listed physical devices. |
| Guest logcat | Captured to separate stdout/stderr files after `emulator-5554` first reports `device`; logs from earlier boot stages are unavailable through this collector. |
| Guest uptime and readiness | Captured only while the managed serial is online; absent uptime, `sys.boot_completed`, or PackageManager probe results are explicitly recorded as unobserved. |
| Gradle worker/device selection and Gradle exit | Gradle stdout/stderr and wrapper exit code are captured. Worker serial, emulator PID, or child-process exit details are available only if AGP/Gradle emits them; if absent, record them as unavailable rather than infer them. |
| Managed emulator stdout/stderr | The prior R1 Gradle stream included some emulator console `INFO |` lines. Capture all Gradle output, but direct emulator stdout/stderr is not independently guaranteed by this procedure. |
| Host process lifecycle | WMI start/stop events are collected if the event provider is available. Preserve PID and `ExitStatus` when emitted; a missing event or field is an evidence gap. |
| Host memory and disk | Counter samples and start/end disk snapshots are captured by the commands above. If a counter fails, retain its error and do not claim a complete sample. |
| Instrumentation XML, `test-result.pb`, HTML | These exist only if Gradle produces them. A missing XML/PB or zero-test HTML summary means instrumentation execution is not proven. |

Use the attempt-specific `collector.stop` marker for guest and host sampling loops. Start the WMI
subscriptions before Gradle and export/unregister them after the task. If a preflight gate fails
before Gradle is launched, write the marker so the already-started collectors exit cleanly.

### 6. Run only the authorized managed preflight, if later approved

Only after all isolation/resource gates pass and diagnostics are active, a future approved run
may use:

```powershell
$evidence = Get-Content -LiteralPath 'C:\Project\TUNTAS\docs\reports\evidence\phase_02d_5a_adb_isolation\active-attempt-path.txt'
Set-Location 'C:\Project\TUNTAS\android'
try {
    .\gradlew.bat :app:tuntasManagedRuntime021A1DebugAndroidTest `
      -PincludeSyncRuntimeAcceptance=true `
      -PruntimeIsolationPreflightOnly=true `
      --rerun-tasks --no-configuration-cache --console=plain 2>&1 |
      ForEach-Object { '{0} {1}' -f [DateTime]::UtcNow.ToString('o'), $_ } |
      Tee-Object -FilePath "$evidence\managed-preflight-gradle.log"
    $gradleExitCode = $LASTEXITCODE
} finally {
    "StopRequestedUtc=$([DateTime]::UtcNow.ToString('o'))" |
      Set-Content -LiteralPath (Join-Path $evidence 'collector.stop')
}
"HostEndUtc=$([DateTime]::UtcNow.ToString('o')) GradleExitCode=$gradleExitCode" |
  Add-Content -LiteralPath "$evidence\managed-preflight-exit.txt"
```

This exact managed task and class gate are intentional. Do not replace them with a connected
task. A `BUILD SUCCESSFUL` result alone is not test evidence; require the selected class, worker
serial, XML test count/result, `test-result.pb`, and HTML report to agree.
The guest collector is stopped through the attempt-specific stop file after Gradle returns. If
Gradle is interrupted outside this `finally` block, create that exact stop file manually from
the collector window after recording the interruption. Do not terminate the emulator or ADB
server as a cleanup shortcut.

Expected managed result locations from prior task output:

- XML and `test-result.pb`:
  `android\app\build\outputs\androidTest-results\managedDevice\debug\tuntasManagedRuntime021A1\`
- HTML:
  `android\app\build\reports\androidTests\managedDevice\debug\allDevices\index.html`

If instrumentation does not run, record the missing XML/PB and the HTML test count as such. Do
not infer success from compilation, APK packaging, Gradle exit code, or a zero-test HTML report.

## Pre-retry checklist — do not execute in this preparation

- [ ] Physical devices disconnected from USB; wireless debugging disconnected/disabled.
- [ ] Initial ADB listing contains no physical or unidentified online device.
- [ ] After managed-device startup, only `emulator-5554` is online.
- [ ] Worker output selects `tuntasManagedRuntime021A1` and `emulator-5554`.
- [ ] `sys.boot_completed=1`; emulator boot is complete; PackageManager readiness is logged.
- [ ] Host available RAM meets the emulator-reported 16,384 MiB recommendation; memory and disk
      samples are being captured.
- [ ] No unrelated emulator/build/container workload is consuming avoidable resources.
- [ ] Guest logcat, host/Gradle output, process lifecycle, resource, and clock-map collectors
      started before managed emulator setup.
- [ ] The host watcher waits by polling `adb devices -l`; no unbounded `adb wait-for-device` is
      used. It issues guest commands only to `emulator-5554` after that serial reports `device`.
- [ ] First-visible, boot-complete, PackageManager-probe, and host/guest uptime timestamps are
      recorded, or their absence is explicitly recorded. No pre-ADB boot logging is claimed.
- [ ] Dry-run selects only the managed-device path and prints the preflight class filter.
- [ ] No connected-device task is in the graph or command.
- [ ] No A–I scenario is selected.
- [ ] Evidence directory is restricted; raw logs will be reviewed and redacted before sharing.

If any item fails, stop before a runtime attempt. Do not use cleanup, wipe, reset, connected-test,
or physical-device ADB commands to work around the failure.

## Findings, risks, and decision

- The lowest-risk isolation method is physical and wireless disconnection plus an explicit ADB
  device-list gate and worker-serial assertion.
- A separate ADB server is not required for that method. Its integration with Gradle/AGP remains
  unverified and is not assumed.
- The project has an explicit managed device and preflight class filter, but no source-level
  protection against manually requesting a connected-device task.
- Current physical-device inventory and current host RAM/disk readiness were not checked because
  ADB/device/Gradle commands were prohibited. Therefore the environment is not yet certified.
- The guest `system_server` exit remains unexplained. Resource pressure is a risk, not a proven
  cause; no OOM kill was evidenced.
- Raw all-buffer logs may contain sensitive system/application data. Keep evidence local and
  redact before sharing or committing.

## Implementation report

- **Verdict:** PREPARATION COMPLETE.
- **ADB isolation method:** RECOMMENDED — physical/wireless disconnection and device-list gate.
- **Dedicated ADB server:** UNRESOLVED; not required by the recommended isolation method.
- **Physical device accessed:** NO.
- **ADB command executed:** NO.
- **Gradle command executed:** NO.
- **Emulator command executed:** NO.
- **Runtime test executed:** NO.
- **Production files changed:** NO.
- **Files changed:** this readiness report, `IMPLEMENTATION_STATUS.md`, and
  `DEVELOPMENT_ROADMAP.md`.
- **Remaining risks:** actual device isolation and resource levels remain unverified; ADB
  separate-server integration is unresolved; the `system_server` exit trigger remains unknown.
- **Readiness decision:** READY FOR APPROVAL of a future diagnostic attempt only. The environment
  itself is **NOT READY TO RUN** until every pre-retry checklist item is verified.

Phase 02D.5 remains **IN PROGRESS / BLOCKED — NOT COMPLETE**. Phase 02D.5-B and Phase 02D.6
remain **NOT STARTED**. No retry is authorized by this preparation.
