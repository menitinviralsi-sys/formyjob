# TUNTAS physical preflight script-level tests.
#
# These tests are intentionally limited to synthetic data and local process
# fixtures. They do not invoke ADB, the physical preflight runner, an emulator,
# Gradle, or any device.

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$commonPath = Join-Path $PSScriptRoot "..\PhysicalPreflight.Common.ps1"
. (Resolve-Path -LiteralPath $commonPath).Path

$script:assertionCount = 0
$script:failureCount = 0
$script:syntheticSerial = "TEST-SERIAL-123456"
$script:otherSyntheticSerial = "TEST-SERIAL-654321"

function Assert-True {
    param(
        [Parameter(Mandatory = $true)]
        [bool]$Condition,
        [Parameter(Mandatory = $true)]
        [string]$Name
    )
    $script:assertionCount++
    if (-not $Condition) {
        $script:failureCount++
        Write-Host "FAIL: $Name" -ForegroundColor Red
    } else {
        Write-Host "PASS: $Name" -ForegroundColor Green
    }
}

function Assert-Equal {
    param(
        [AllowNull()]
        $Actual,
        [AllowNull()]
        $Expected,
        [Parameter(Mandatory = $true)]
        [string]$Name
    )
    $condition = if ($null -eq $Actual -and $null -eq $Expected) {
        $true
    } else {
        [string]::Equals([string]$Actual, [string]$Expected, [StringComparison]::Ordinal)
    }
    Assert-True -Condition $condition -Name $Name
}

function Assert-Match {
    param(
        [AllowNull()]
        [string]$Actual,
        [Parameter(Mandatory = $true)]
        [string]$Pattern,
        [Parameter(Mandatory = $true)]
        [string]$Name
    )
    Assert-True -Condition ($null -ne $Actual -and $Actual -match $Pattern) -Name $Name
}

function Assert-NotContains {
    param(
        [AllowNull()]
        [string]$Text,
        [Parameter(Mandatory = $true)]
        [string]$Forbidden,
        [Parameter(Mandatory = $true)]
        [string]$Name
    )
    $condition = $null -eq $Text -or
        $Text.IndexOf($Forbidden, [StringComparison]::OrdinalIgnoreCase) -lt 0
    Assert-True -Condition $condition -Name $Name
}

function Assert-Contains {
    param(
        [AllowNull()]
        [string]$Text,
        [Parameter(Mandatory = $true)]
        [string]$Expected,
        [Parameter(Mandatory = $true)]
        [string]$Name
    )
    $condition = $null -ne $Text -and
        $Text.IndexOf($Expected, [StringComparison]::OrdinalIgnoreCase) -ge 0
    Assert-True -Condition $condition -Name $Name
}

function Assert-Throws {
    param(
        [Parameter(Mandatory = $true)]
        [scriptblock]$Action,
        [Parameter(Mandatory = $true)]
        [string]$Name
    )
    $threw = $false
    try {
        & $Action | Out-Null
    } catch {
        $threw = $true
    }
    Assert-True -Condition $threw -Name $Name
}

$repositoryRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..\..")).Path
$sandbox = Join-Path $env:TEMP ("tuntas-preflight-tests-" + [Guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $sandbox -ErrorAction Stop | Out-Null

try {
    # A. Exact evidence root and timestamped attempt directory.
    $expectedEvidenceRoot = [IO.Path]::GetFullPath(
        (Join-Path $repositoryRoot "docs\reports\evidence\phase_02d_5a_8")
    )
    $actualEvidenceRoot = Get-PreflightEvidenceRoot -RepositoryRoot $repositoryRoot
    Assert-Equal -Actual $actualEvidenceRoot -Expected $expectedEvidenceRoot `
        -Name "A1 evidence root resolves to the exact approved path"
    Assert-Match -Actual ([IO.Path]::GetFileName($actualEvidenceRoot)) `
        -Pattern "^phase_02d_5a_8$" `
        -Name "A2 evidence root uses the exact phase directory name"

    $attemptId = New-PreflightAttemptId
    Assert-Match -Actual $attemptId -Pattern "^\d{8}T\d{9}Z$" `
        -Name "A3 attempt identifier is a UTC millisecond timestamp"
    $evidence = Initialize-PreflightEvidenceDirectory `
        -RepositoryRoot $sandbox -AttemptId $attemptId
    Assert-True -Condition (Test-Path -LiteralPath $evidence.OutputDirectory -PathType Container) `
        -Name "A4 attempt evidence directory was created"
    Assert-Equal -Actual (Split-Path -Parent $evidence.OutputDirectory) `
        -Expected $evidence.EvidenceRoot `
        -Name "A5 attempt directory is a direct child of the approved root"
    Assert-Equal -Actual ([IO.Path]::GetFileName($evidence.OutputDirectory)) `
        -Expected $attemptId `
        -Name "A6 attempt directory uses the timestamp identifier"
    Assert-True -Condition (Test-PreflightPathWithinRoot `
            -Path $evidence.EventLogPath -Root $evidence.OutputDirectory) `
        -Name "A7 event log remains inside the attempt directory"

    # B. Path traversal and external destination rejection.
    Assert-Throws {
        Resolve-PreflightEvidencePath -RepositoryRoot $sandbox `
            -RelativePath "..\escape"
    } -Name "B1 parent traversal is rejected"
    Assert-Throws {
        Resolve-PreflightEvidencePath -RepositoryRoot $sandbox `
            -RelativePath "nested\..\..\escape"
    } -Name "B2 nested traversal is rejected"
    Assert-Throws {
        Resolve-PreflightEvidencePath -RepositoryRoot $sandbox `
            -RelativePath (Join-Path $sandbox "outside.json")
    } -Name "B3 absolute external destination is rejected"
    Assert-Throws {
        Resolve-PreflightEvidencePath -RepositoryRoot $sandbox `
            -RelativePath "\\server\share\outside.json"
    } -Name "B4 UNC external destination is rejected"
    Assert-Throws {
        Initialize-PreflightEvidenceDirectory -RepositoryRoot $sandbox `
            -AttemptId "..\escape"
    } -Name "B5 traversal attempt identifier is rejected"
    Assert-Throws {
        Initialize-PreflightEvidenceDirectory -RepositoryRoot $sandbox `
            -AttemptId $attemptId
    } -Name "B6 existing attempt directory is not silently reused"
    Assert-Throws {
        Write-PreflightEvent -EventLogPath (Join-Path $sandbox "outside-events.jsonl") `
            -EvidenceDirectory $evidence.OutputDirectory `
            -EvidenceRoot $evidence.EvidenceRoot `
            -Event "test" -Name "outside" -SensitiveValues @($script:syntheticSerial)
    } -Name "B7 event logging outside the attempt directory is rejected"
    Assert-Throws {
        Write-PreflightJsonEvidence -Path (Join-Path $sandbox "outside.json") `
            -InputObject @{ test = $true } `
            -EvidenceDirectory $evidence.OutputDirectory `
            -EvidenceRoot $evidence.EvidenceRoot `
            -SensitiveValues @($script:syntheticSerial)
    } -Name "B8 JSON evidence outside the attempt directory is rejected"

    # C. Central serial redaction.
    $redactedText = Protect-PreflightText `
        -Text "device $script:syntheticSerial is online" `
        -SensitiveValues @($script:syntheticSerial)
    Assert-NotContains -Text $redactedText -Forbidden $script:syntheticSerial `
        -Name "C1 serial is removed from text"
    Assert-Contains -Text $redactedText -Expected "DEVICE-01" `
        -Name "C2 deterministic device alias is used"
    $redactedCommand = Format-PreflightCommandLine `
        -Arguments @("-s", $script:syntheticSerial, "shell", "getprop") `
        -SensitiveValues @($script:syntheticSerial)
    Assert-NotContains -Text $redactedCommand -Forbidden $script:syntheticSerial `
        -Name "C3 logged command line redacts the serial"
    Assert-Match -Actual $redactedCommand -Pattern "^-s DEVICE-01 " `
        -Name "C4 logged command line uses the alias placeholder"

    $redactionObject = [pscustomobject]@{
        serial = $script:syntheticSerial
        nested = @{ value = "prefix-$script:syntheticSerial-suffix" }
    }
    Write-PreflightJsonEvidence -Path (Join-Path $evidence.OutputDirectory "redaction.json") `
        -InputObject $redactionObject `
        -EvidenceDirectory $evidence.OutputDirectory `
        -EvidenceRoot $evidence.EvidenceRoot `
        -SensitiveValues @($script:syntheticSerial)
    $redactionJson = Get-Content -LiteralPath (
        Join-Path $evidence.OutputDirectory "redaction.json"
    ) -Raw
    Assert-NotContains -Text $redactionJson -Forbidden $script:syntheticSerial `
        -Name "C5 serial is not persisted in JSON evidence"
    Assert-Contains -Text $redactionJson -Expected "DEVICE-01" `
        -Name "C6 JSON evidence preserves the alias"

    Write-PreflightEvent -EventLogPath $evidence.EventLogPath `
        -EvidenceDirectory $evidence.OutputDirectory `
        -EvidenceRoot $evidence.EvidenceRoot `
        -Event "redaction-test" -Name "synthetic" `
        -Data @{ serial = $script:syntheticSerial } `
        -SensitiveValues @($script:syntheticSerial)
    $eventText = Get-Content -LiteralPath $evidence.EventLogPath -Raw
    Assert-NotContains -Text $eventText -Forbidden $script:syntheticSerial `
        -Name "C7 serial is not persisted in the event log"

    $processResult = Invoke-PreflightProcessCapture -Name "synthetic-echo" `
        -FilePath $env:ComSpec `
        -Arguments @("/d", "/s", "/c", "echo $script:syntheticSerial")
    Assert-Equal -Actual $processResult.ExitCode -Expected 0 `
        -Name "C8 synthetic process capture completed"
    $processFiles = Save-PreflightProcessEvidence -Result $processResult `
        -Prefix "001-synthetic-echo" `
        -EvidenceDirectory $evidence.OutputDirectory `
        -EvidenceRoot $evidence.EvidenceRoot `
        -SensitiveValues @($script:syntheticSerial)
    $stdoutText = Get-Content -LiteralPath $processFiles.StdoutPath -Raw
    Assert-NotContains -Text $stdoutText -Forbidden $script:syntheticSerial `
        -Name "C9 captured stdout is redacted before persistence"
    Assert-Contains -Text $stdoutText -Expected "DEVICE-01" `
        -Name "C10 captured stdout preserves the alias"
    $syntheticStderr = [pscustomobject]@{
        Stdout = ""
        Stderr = "failure for $script:syntheticSerial"
    }
    $stderrFiles = Save-PreflightProcessEvidence -Result $syntheticStderr `
        -Prefix "002-synthetic-stderr" `
        -EvidenceDirectory $evidence.OutputDirectory `
        -EvidenceRoot $evidence.EvidenceRoot `
        -SensitiveValues @($script:syntheticSerial)
    $stderrText = Get-Content -LiteralPath $stderrFiles.StderrPath -Raw
    Assert-NotContains -Text $stderrText -Forbidden $script:syntheticSerial `
        -Name "C11 captured stderr is redacted before persistence"

    $allEvidenceText = @(
        Get-ChildItem -LiteralPath $evidence.OutputDirectory -File |
            Get-Content -Raw
    ) -join "`n"
    Assert-NotContains -Text $allEvidenceText -Forbidden $script:syntheticSerial `
        -Name "C12 synthetic serial appears in no persisted evidence file"

    # D. Exception and error messages.
    $safeError = Get-PreflightSafeErrorMessage `
        -Message "adb -s $script:syntheticSerial failed" `
        -SensitiveValues @($script:syntheticSerial)
    Assert-NotContains -Text $safeError -Forbidden $script:syntheticSerial `
        -Name "D1 exception message redacts the serial"
    Assert-Contains -Text $safeError -Expected "DEVICE-01" `
        -Name "D2 exception message preserves the alias"
    $safeEmptyError = Get-PreflightSafeErrorMessage -Message "" `
        -SensitiveValues @($script:syntheticSerial)
    Assert-Equal -Actual $safeEmptyError -Expected "The physical preflight failed." `
        -Name "D3 empty exception message becomes a safe generic message"

    # E/F. Android release and API identity validation.
    $acceptedIdentity = Test-PhysicalDeviceIdentity `
        -Manufacturer "TECNO" -Model "KM7" -AndroidRelease "15" `
        -ApiLevel "35" -BootCompleted "1"
    Assert-True -Condition $acceptedIdentity.Accepted `
        -Name "E1 TECNO KM7 Android 15 API 35 is accepted"
    Assert-Equal -Actual $acceptedIdentity.AndroidRelease -Expected "15" `
        -Name "E2 release is preserved independently"
    Assert-Equal -Actual $acceptedIdentity.ApiLevel -Expected "35" `
        -Name "E3 API level is preserved independently"

    $normalizedIdentity = Test-PhysicalDeviceIdentity `
        -Manufacturer " tecno " -Model " tecno   km7 " -AndroidRelease " 15 " `
        -ApiLevel " 35 " -BootCompleted " 1 "
    Assert-True -Condition $normalizedIdentity.Accepted `
        -Name "E4 normalized manufacturer/model/release/API/boot values are accepted"

    $android14 = Test-PhysicalDeviceIdentity `
        -Manufacturer "TECNO" -Model "KM7" -AndroidRelease "14" `
        -ApiLevel "35" -BootCompleted "1"
    Assert-True -Condition (-not $android14.Accepted -and
        ($android14.Reasons -contains "ANDROID_RELEASE")) `
        -Name "F1 Android 14 is rejected by the release check"

    $android16 = Test-PhysicalDeviceIdentity `
        -Manufacturer "TECNO" -Model "KM7" -AndroidRelease "16" `
        -ApiLevel "35" -BootCompleted "1"
    Assert-True -Condition (-not $android16.Accepted -and
        ($android16.Reasons -contains "ANDROID_RELEASE")) `
        -Name "F2 Android 16 is rejected by the release check"

    $unknownRelease = Test-PhysicalDeviceIdentity `
        -Manufacturer "TECNO" -Model "KM7" -AndroidRelease "VanillaIceCream" `
        -ApiLevel "35" -BootCompleted "1"
    Assert-True -Condition (-not $unknownRelease.Accepted -and
        ($unknownRelease.Reasons -contains "ANDROID_RELEASE")) `
        -Name "F3 unknown Android release is rejected"

    $wrongApi = Test-PhysicalDeviceIdentity `
        -Manufacturer "TECNO" -Model "KM7" -AndroidRelease "15" `
        -ApiLevel "34" -BootCompleted "1"
    Assert-True -Condition (-not $wrongApi.Accepted -and
        ($wrongApi.Reasons -contains "API_LEVEL") -and
        -not ($wrongApi.Reasons -contains "ANDROID_RELEASE")) `
        -Name "F4 API other than 35 is rejected independently"

    $wrongManufacturer = Test-PhysicalDeviceIdentity `
        -Manufacturer "SAMSUNG" -Model "KM7" -AndroidRelease "15" `
        -ApiLevel "35" -BootCompleted "1"
    Assert-True -Condition (-not $wrongManufacturer.Accepted -and
        ($wrongManufacturer.Reasons -contains "MANUFACTURER")) `
        -Name "F5 unknown manufacturer is rejected"

    $wrongModel = Test-PhysicalDeviceIdentity `
        -Manufacturer "TECNO" -Model "PIXEL" -AndroidRelease "15" `
        -ApiLevel "35" -BootCompleted "1"
    Assert-True -Condition (-not $wrongModel.Accepted -and
        ($wrongModel.Reasons -contains "MODEL")) `
        -Name "F6 unknown model is rejected"

    $notBooted = Test-PhysicalDeviceIdentity `
        -Manufacturer "TECNO" -Model "KM7" -AndroidRelease "15" `
        -ApiLevel "35" -BootCompleted "0"
    Assert-True -Condition (-not $notBooted.Accepted -and
        ($notBooted.Reasons -contains "BOOT_COMPLETED")) `
        -Name "F7 incomplete boot is rejected"

    # G/H. USB, wireless, emulator, and extra-device inventory.
    $usbInventoryText = @(
        "List of devices attached",
        "$script:syntheticSerial`tdevice usb:1-1 product:KM7 model:KM7 device:KM7 transport_id:1",
        ""
    ) -join "`r`n"
    $usbInventory = Read-AdbDeviceInventory -Stdout $usbInventoryText `
        -AuthorizedSerial $script:syntheticSerial
    Assert-True -Condition $usbInventory.Accepted `
        -Name "G1 exactly one authorized USB device is accepted"
    Assert-Equal -Actual $usbInventory.State -Expected "device" `
        -Name "G2 authorized device state is preserved"
    Assert-Equal -Actual $usbInventory.Transport -Expected "usb" `
        -Name "G3 USB transport is preserved"
    Assert-Equal -Actual $usbInventory.TransportId -Expected "usb:1-1" `
        -Name "G4 USB transport identifier is preserved"
    Assert-Equal -Actual $usbInventory.ListedDeviceCount -Expected 1 `
        -Name "G5 discovered device count is preserved"
    Assert-True -Condition $usbInventory.ExactlyOneAuthorizedDevice `
        -Name "G6 exactly-one-authorized-device flag is set"
    $usbJson = $usbInventory | ConvertTo-Json -Compress
    Assert-NotContains -Text $usbJson -Forbidden $script:syntheticSerial `
        -Name "G7 accepted inventory summary contains no serial"

    $noDevice = Read-AdbDeviceInventory -Stdout "List of devices attached`r`n" `
        -AuthorizedSerial $script:syntheticSerial
    Assert-True -Condition (-not $noDevice.Accepted -and
        $noDevice.ReasonCode -eq "NO_DEVICE") `
        -Name "H1 empty inventory is rejected"

    $extraDeviceText = @(
        "List of devices attached",
        "$script:syntheticSerial`tdevice usb:1-1 product:KM7 model:KM7 device:KM7 transport_id:1",
        "$script:otherSyntheticSerial`tdevice usb:1-2 product:OTHER model:OTHER device:OTHER transport_id:2",
        ""
    ) -join "`r`n"
    $extraDevice = Read-AdbDeviceInventory -Stdout $extraDeviceText `
        -AuthorizedSerial $script:syntheticSerial
    Assert-True -Condition (-not $extraDevice.Accepted -and
        $extraDevice.ReasonCode -eq "DEVICE_COUNT" -and
        $extraDevice.ListedDeviceCount -eq 2) `
        -Name "H2 extra-device inventory is rejected and counted"
    $extraJson = $extraDevice | ConvertTo-Json -Compress
    Assert-NotContains -Text $extraJson -Forbidden $script:syntheticSerial `
        -Name "H3 rejected extra-device summary contains no authorized serial"
    Assert-NotContains -Text $extraJson -Forbidden $script:otherSyntheticSerial `
        -Name "H4 rejected extra-device summary contains no other serial"

    $mismatched = Read-AdbDeviceInventory -Stdout (@(
        "List of devices attached",
        "$script:otherSyntheticSerial`tdevice usb:1-2 product:OTHER model:OTHER device:OTHER transport_id:2",
        ""
    ) -join "`r`n") -AuthorizedSerial $script:syntheticSerial
    Assert-True -Condition (-not $mismatched.Accepted -and
        $mismatched.ReasonCode -eq "UNAUTHORIZED_DEVICE") `
        -Name "H5 a single mismatched device is rejected"

    $offline = Read-AdbDeviceInventory -Stdout (@(
        "List of devices attached",
        "$script:syntheticSerial`toffline usb:1-1 transport_id:1",
        ""
    ) -join "`r`n") -AuthorizedSerial $script:syntheticSerial
    Assert-True -Condition (-not $offline.Accepted -and
        $offline.ReasonCode -eq "DEVICE_STATE") `
        -Name "H6 non-online device state is rejected"

    $noUsb = Read-AdbDeviceInventory -Stdout (@(
        "List of devices attached",
        "$script:syntheticSerial`tdevice product:KM7 model:KM7 device:KM7 transport_id:1",
        ""
    ) -join "`r`n") -AuthorizedSerial $script:syntheticSerial
    Assert-True -Condition (-not $noUsb.Accepted -and
        $noUsb.ReasonCode -eq "TRANSPORT_NOT_USB") `
        -Name "H7 missing USB transport metadata is rejected"

    $emulator = Read-AdbDeviceInventory -Stdout (@(
        "List of devices attached",
        "emulator-5554`tdevice usb:1-1 transport_id:1",
        ""
    ) -join "`r`n") -AuthorizedSerial "emulator-5554"
    Assert-True -Condition (-not $emulator.Accepted -and
        $emulator.ReasonCode -eq "EMULATOR_OR_WIRELESS") `
        -Name "H8 emulator inventory is rejected"

    $wireless = Read-AdbDeviceInventory -Stdout (@(
        "List of devices attached",
        "192.168.1.50:5555`tdevice transport_id:1",
        ""
    ) -join "`r`n") -AuthorizedSerial "192.168.1.50:5555"
    Assert-True -Condition (-not $wireless.Accepted -and
        $wireless.ReasonCode -eq "EMULATOR_OR_WIRELESS") `
        -Name "H9 wireless ADB inventory is rejected"

    # I/J. Static inspection of the isolated WorkManager fixture and the
    # production database/session boundary.
    $syncDirectory = Join-Path $repositoryRoot `
        "android\app\src\androidTest\java\id\mfahmifauzy\tuntas\data\sync"
    $physicalTestPath = Join-Path $syncDirectory `
        "SyncRuntimePhysicalIsolationPreflightInstrumentedTest.java"
    $workManagerFixturePath = Join-Path $syncDirectory "SyncRuntimeWorkManagerFixture.java"
    $workerFactoryPath = Join-Path $syncDirectory "SyncRuntimeTestWorkerFactory.java"
    $physicalTest = Get-Content -LiteralPath $physicalTestPath -Raw
    $workManagerFixture = Get-Content -LiteralPath $workManagerFixturePath -Raw
    $workerFactory = Get-Content -LiteralPath $workerFactoryPath -Raw

    Assert-Contains -Text $physicalTest -Expected "SyncRuntimeWorkManagerFixture" `
        -Name "I1 physical preflight uses the isolated WorkManager fixture"
    Assert-Contains -Text $physicalTest -Expected "assertZeroWorkState" `
        -Name "I2 physical preflight asserts zero WorkManager state"
    Assert-Contains -Text $physicalTest -Expected "getCreatedWorkerCount" `
        -Name "I3 physical preflight asserts no test worker was created"
    Assert-Contains -Text $physicalTest -Expected "beforePreflight" `
        -Name "I4 WorkManager state is observed before the preflight body"
    Assert-Contains -Text $physicalTest -Expected "afterPreflight" `
        -Name "I5 WorkManager state is observed after the preflight body"
    Assert-Contains -Text $workManagerFixture -Expected "TestWorkManagerImplKt.createTestWorkManagerImpl" `
        -Name "I6 fixture creates a test-only WorkManager instance"
    Assert-NotContains -Text $workManagerFixture -Forbidden "WorkManagerTestInitHelper.initializeTestWorkManager(" `
        -Name "I7 fixture does not invoke the process-global WorkManager initializer"
    Assert-NotContains -Text $workManagerFixture -Forbidden ".setDelegate(" `
        -Name "I7b fixture does not replace the process-global WorkManager delegate"
    Assert-NotContains -Text $workManagerFixture -Forbidden "WorkManager.getInstance" `
        -Name "I8 fixture does not query WorkManager.getInstance"
    Assert-Contains -Text $workManagerFixture -Expected "getAllWorkSpecIds" `
        -Name "I9 fixture reads isolated WorkSpec records"
    Assert-Contains -Text $workManagerFixture -Expected "getAllUnfinishedWork" `
        -Name "I10 fixture reads isolated unfinished work"
    Assert-Contains -Text $workManagerFixture -Expected "getScheduledWork" `
        -Name "I11 fixture reads isolated scheduled work"
    Assert-Contains -Text $workManagerFixture -Expected "getRunningWork" `
        -Name "I12 fixture reads isolated running work"
    Assert-Contains -Text $workManagerFixture -Expected "getRecentlyCompletedWork" `
        -Name "I13 fixture reads isolated completed work"
    Assert-Contains -Text $workerFactory -Expected "getCreatedWorkerCount" `
        -Name "I14 test WorkerFactory records worker creation attempts"
    Assert-Contains -Text $physicalTest -Expected "validateDatabaseName(`"tuntas_local_cache`")" `
        -Name "J1 production database name is used only as a rejection fixture"
    Assert-NotContains -Text $physicalTest -Forbidden "TokenVault" `
        -Name "J2 physical preflight does not reference production TokenVault"
    Assert-NotContains -Text $physicalTest -Forbidden "EncryptedSharedPreferences" `
        -Name "J3 physical preflight does not reference production encrypted session preferences"
    Assert-NotContains -Text $physicalTest -Forbidden "AppContainer" `
        -Name "J4 physical preflight does not reference production AppContainer"
    Assert-NotContains -Text $physicalTest -Forbidden "WorkManager.getInstance" `
        -Name "J5 physical preflight does not query the production WorkManager singleton"
    Assert-NotContains -Text $physicalTest -Forbidden "tuntas_local_cache`", testContext" `
        -Name "J6 physical preflight does not open the production database"
    Assert-Contains -Text $physicalTest -Expected "getStoragePackageName" `
        -Name "J7 physical preflight verifies the isolated session package"
} finally {
    if (Test-Path -LiteralPath $sandbox) {
        Remove-Item -LiteralPath $sandbox -Recurse -Force -ErrorAction SilentlyContinue
    }
}

if ($script:failureCount -gt 0) {
    Write-Host "SCRIPT TESTS FAILED: $script:failureCount failure(s) out of $script:assertionCount assertion(s)." `
        -ForegroundColor Red
    exit 1
}
Write-Host "SCRIPT TESTS PASSED: $script:assertionCount assertions, 0 failures." `
    -ForegroundColor Green
exit 0
