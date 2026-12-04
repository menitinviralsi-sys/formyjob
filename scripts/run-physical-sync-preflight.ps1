[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$AuthorizedSerial,

    [Parameter(Mandatory = $true)]
    [ValidateScript({ Test-Path -LiteralPath $_ -PathType Leaf })]
    [string]$AdbPath,

    [switch]$ConfirmOwnerApprovedPreflight
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$commonPath = Join-Path $PSScriptRoot "PhysicalPreflight.Common.ps1"
. $commonPath

$expectedTargetPackage = "id.mfahmifauzy.tuntas"
$expectedTestPackage = "id.mfahmifauzy.tuntas.test"
$expectedTestClass = "id.mfahmifauzy.tuntas.data.sync.SyncRuntimePhysicalIsolationPreflightInstrumentedTest"
$expectedRunner = "androidx.test.runner.AndroidJUnitRunner"
$script:authorizedSerial = $AuthorizedSerial
$script:sensitiveValues = @($AuthorizedSerial)
$script:commandIndex = 0
$script:approvedRunStarted = $false
$script:logcatDumpCaptured = $false
$script:adbPath = $null
$script:evidence = $null
$script:evidenceRoot = $null
$script:outputDirectory = $null
$script:eventLogPath = $null
$script:failureMessage = $null

function Write-Event {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Event,
        [Parameter(Mandatory = $true)]
        [string]$Name,
        [hashtable]$Data = @{}
    )

    if ($null -eq $script:eventLogPath) {
        return
    }
    Write-PreflightEvent -EventLogPath $script:eventLogPath `
        -EvidenceDirectory $script:outputDirectory `
        -EvidenceRoot $script:evidenceRoot `
        -Event $Event -Name $Name -Data $Data `
        -SensitiveValues $script:sensitiveValues
}

function Invoke-CapturedProcess {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Name,
        [Parameter(Mandatory = $true)]
        [string]$FilePath,
        [Parameter(Mandatory = $true)]
        [string[]]$Arguments,
        [int]$TimeoutSeconds = 120,
        [bool]$PersistOutput = $true
    )

    $script:commandIndex++
    $prefix = "{0:D3}-{1}" -f $script:commandIndex, (
        $Name -replace "[^A-Za-z0-9_-]", "_"
    )
    $startedUtc = [DateTime]::UtcNow
    $redactedCommandLine = Format-PreflightCommandLine -Arguments $Arguments `
        -SensitiveValues $script:sensitiveValues
    Write-Event -Event "process-start" -Name $Name -Data @{
        startedUtc = $startedUtc.ToString("o")
        argumentCount = @($Arguments).Count
        commandLineRedacted = $redactedCommandLine
    }

    $result = Invoke-PreflightProcessCapture -Name $Name -FilePath $FilePath `
        -Arguments $Arguments -TimeoutSeconds $TimeoutSeconds

    $stdoutFile = $null
    $stderrFile = $null
    if ($PersistOutput) {
        $files = Save-PreflightProcessEvidence -Result $result -Prefix $prefix `
            -EvidenceDirectory $script:outputDirectory `
            -EvidenceRoot $script:evidenceRoot `
            -SensitiveValues $script:sensitiveValues
        $stdoutFile = $files.StdoutFile
        $stderrFile = $files.StderrFile
    }

    Write-Event -Event "process-stop" -Name $Name -Data @{
        exitCode = $result.ExitCode
        timedOut = $result.TimedOut
        finishedUtc = $result.FinishedUtc.ToString("o")
        stdoutFile = $stdoutFile
        stderrFile = $stderrFile
    }
    return $result
}

function Invoke-TargetAdb {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Name,
        [Parameter(Mandatory = $true)]
        [string[]]$Arguments,
        [int]$TimeoutSeconds = 120,
        [switch]$CaptureFailure
    )

    $targetArguments = @("-s", $script:authorizedSerial) + @($Arguments)
    $result = Invoke-CapturedProcess -Name $Name -FilePath $script:adbPath `
        -Arguments $targetArguments -TimeoutSeconds $TimeoutSeconds
    if (($result.TimedOut -or $result.ExitCode -ne 0) -and -not $CaptureFailure) {
        if ($result.TimedOut) {
            throw "$Name exceeded its $TimeoutSeconds second timeout."
        }
        throw "$Name failed with exit code $($result.ExitCode). See captured stdout/stderr."
    }
    return $result
}

function Get-HostSnapshot {
    $computer = Get-CimInstance -ClassName Win32_ComputerSystem
    $memory = Get-CimInstance -ClassName Win32_PerfFormattedData_PerfOS_Memory
    if ($null -eq $computer -or $null -eq $memory) {
        throw "Host memory measurements are unavailable."
    }
    $disks = @(Get-CimInstance -ClassName Win32_LogicalDisk -Filter "DriveType = 3" |
        ForEach-Object {
            [pscustomobject]@{
                volume = $_.DeviceID
                sizeBytes = [long]$_.Size
                freeBytes = [long]$_.FreeSpace
            }
        })
    if ($disks.Count -eq 0) {
        throw "Host disk measurements are unavailable."
    }
    return [pscustomobject]@{
        hostUtc = [DateTime]::UtcNow.ToString("o")
        totalPhysicalBytes = [long]$computer.TotalPhysicalMemory
        availablePhysicalBytes = [long]$memory.AvailableBytes
        committedBytes = [long]$memory.CommittedBytes
        commitLimitBytes = [long]$memory.CommitLimit
        disks = $disks
    }
}

function Save-HostSnapshot {
    param([Parameter(Mandatory = $true)][string]$Phase)
    $snapshot = Get-HostSnapshot
    $snapshotPath = Join-Path $script:outputDirectory "host-$Phase.json"
    Write-PreflightJsonEvidence -Path $snapshotPath -InputObject $snapshot `
        -EvidenceDirectory $script:outputDirectory `
        -EvidenceRoot $script:evidenceRoot `
        -SensitiveValues $script:sensitiveValues
    Write-Event -Event "host-resource-snapshot" -Name $Phase -Data @{
        snapshotFile = [IO.Path]::GetFileName($snapshotPath)
    }
}

function Save-GuestLogcatDump {
    param([Parameter(Mandatory = $true)][string]$Phase)

    if ($null -eq $script:adbPath -or $script:logcatDumpCaptured) {
        return
    }
    try {
        $result = Invoke-CapturedProcess -Name "guest-logcat-$Phase" `
            -FilePath $script:adbPath `
            -Arguments @(
                "-s", $script:authorizedSerial,
                "logcat", "-d", "-b", "all", "-v", "monotonic", "-t", "5000"
            ) -TimeoutSeconds 30
        $script:logcatDumpCaptured = $true
        Write-Event -Event "guest-logcat-dump" -Name $Phase -Data @{
            exitCode = $result.ExitCode
            timedOut = $result.TimedOut
            buffers = "all"
            lineLimit = 5000
        }
    } catch {
        $safeMessage = Get-PreflightSafeErrorMessage -Message $_.Exception.Message `
            -SensitiveValues $script:sensitiveValues
        Write-Event -Event "guest-logcat-unavailable" -Name $Phase -Data @{
            reason = $safeMessage
        }
    }
}

function Get-ApkIdentity {
    param(
        [Parameter(Mandatory = $true)]
        [string]$ApkPath,
        [Parameter(Mandatory = $true)]
        [string]$AaptPath,
        [Parameter(Mandatory = $true)]
        [string]$ApksignerPath,
        [Parameter(Mandatory = $true)]
        [string]$Name
    )

    $badging = Invoke-CapturedProcess -Name "$Name-badging" -FilePath $AaptPath `
        -Arguments @("dump", "badging", $ApkPath)
    if ($badging.TimedOut -or $badging.ExitCode -ne 0 -or
        $badging.Stdout -notmatch "(?m)^package: name='([^']+)'") {
        throw "Could not inspect the package name in $Name."
    }
    $packageName = $Matches[1]

    $signature = Invoke-CapturedProcess -Name "$Name-signature" `
        -FilePath $ApksignerPath `
        -Arguments @("verify", "--verbose", "--print-certs", $ApkPath)
    if ($signature.TimedOut -or $signature.ExitCode -ne 0 -or
        $signature.Stdout -notmatch "(?im)certificate SHA-256 digest:\s*([0-9a-f:]+)") {
        throw "Could not verify the APK signature for $Name."
    }
    $certificateDigest = $Matches[1] -replace ":", ""

    return [pscustomobject]@{
        name = $Name
        path = $ApkPath
        packageName = $packageName
        sha256 = (Get-FileHash -LiteralPath $ApkPath -Algorithm SHA256).Hash
        certificateSha256 = $certificateDigest.ToLowerInvariant()
    }
}

try {
    $repositoryRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
    $script:evidence = Initialize-PreflightEvidenceDirectory `
        -RepositoryRoot $repositoryRoot
    $script:evidenceRoot = $script:evidence.EvidenceRoot
    $script:outputDirectory = $script:evidence.OutputDirectory
    $script:eventLogPath = $script:evidence.EventLogPath
    $androidRoot = Join-Path $repositoryRoot "android"
    $script:adbPath = (Resolve-Path -LiteralPath $AdbPath).Path

    Write-Event -Event "preflight-start" -Name "physical-sync-preflight" -Data @{
        evidenceRoot = $script:evidenceRoot
        attemptDirectory = [IO.Path]::GetFileName($script:outputDirectory)
        deviceAlias = $script:evidence.DeviceAlias
        serialRedactionEnabled = $true
    }

    if (Test-PreflightRejectedSerialPattern -Serial $script:authorizedSerial) {
        throw "Emulator and wireless ADB serials are not accepted."
    }

    $inventoryResult = Invoke-CapturedProcess -Name "adb-devices-inventory" `
        -FilePath $script:adbPath -Arguments @("devices", "-l") `
        -PersistOutput $false
    if ($inventoryResult.TimedOut) {
        throw "ADB device inventory exceeded its timeout."
    }
    if ($inventoryResult.ExitCode -ne 0) {
        throw "ADB device inventory failed with exit code $($inventoryResult.ExitCode)."
    }
    $inventory = Read-AdbDeviceInventory -Stdout $inventoryResult.Stdout `
        -AuthorizedSerial $script:authorizedSerial
    $inventoryResult.Stdout = ""
    $inventoryResult.Stderr = ""
    $inventoryPath = Join-Path $script:outputDirectory "device-inventory-summary.json"
    Write-PreflightJsonEvidence -Path $inventoryPath -InputObject $inventory `
        -EvidenceDirectory $script:outputDirectory `
        -EvidenceRoot $script:evidenceRoot `
        -SensitiveValues $script:sensitiveValues
    if (-not $inventory.Accepted) {
        Write-Event -Event "adb-inventory-rejected" -Name "selected-device" -Data @{
            reasonCode = $inventory.ReasonCode
            listedDeviceCount = $inventory.ListedDeviceCount
            exactlyOneDevice = $inventory.ExactlyOneDevice
        }
        throw "ADB device inventory rejected: $($inventory.Reason)"
    }
    Write-Event -Event "adb-inventory-accepted" -Name "selected-device" -Data @{
        listedDeviceCount = $inventory.ListedDeviceCount
        exactlyOneAuthorizedDevice = $inventory.ExactlyOneAuthorizedDevice
        state = $inventory.State
        transport = $inventory.Transport
        transportId = $inventory.TransportId
        usbTransportVerified = $inventory.UsbTransportVerified
        deviceAlias = $inventory.DeviceAlias
    }

    $manufacturer = (Invoke-TargetAdb -Name "device-manufacturer" `
        -Arguments @("shell", "getprop", "ro.product.manufacturer")).Stdout.Trim()
    $model = (Invoke-TargetAdb -Name "device-model" `
        -Arguments @("shell", "getprop", "ro.product.model")).Stdout.Trim()
    $androidRelease = (Invoke-TargetAdb -Name "device-android-release" `
        -Arguments @("shell", "getprop", "ro.build.version.release")).Stdout.Trim()
    $apiLevel = (Invoke-TargetAdb -Name "device-api-level" `
        -Arguments @("shell", "getprop", "ro.build.version.sdk")).Stdout.Trim()
    $bootCompleted = (Invoke-TargetAdb -Name "device-boot-complete" `
        -Arguments @("shell", "getprop", "sys.boot_completed")).Stdout.Trim()

    $identity = Test-PhysicalDeviceIdentity -Manufacturer $manufacturer `
        -Model $model -AndroidRelease $androidRelease -ApiLevel $apiLevel `
        -BootCompleted $bootCompleted
    $identityPath = Join-Path $script:outputDirectory "device-identity.json"
    Write-PreflightJsonEvidence -Path $identityPath -InputObject $identity `
        -EvidenceDirectory $script:outputDirectory `
        -EvidenceRoot $script:evidenceRoot `
        -SensitiveValues $script:sensitiveValues
    if (-not $identity.Accepted) {
        Write-Event -Event "device-identity-rejected" -Name "selected-device" -Data @{
            reasons = $identity.Reasons
            manufacturer = $identity.Manufacturer
            model = $identity.Model
            androidRelease = $identity.AndroidRelease
            apiLevel = $identity.ApiLevel
            bootCompleted = $identity.BootCompleted
        }
        throw "The selected device did not match the required TECNO KM7 Android 15 API 35 identity: $($identity.Reasons -join ', ')."
    }

    $guestUptime = (Invoke-TargetAdb -Name "guest-uptime-baseline" `
        -Arguments @("shell", "cat", "/proc/uptime")).Stdout.Trim()
    Write-Event -Event "device-identity-accepted" -Name "TECNO-KM7-Android-15-API-35" -Data @{
        manufacturer = $identity.Manufacturer
        model = $identity.Model
        androidRelease = $identity.AndroidRelease
        apiLevel = $identity.ApiLevel
        bootCompleted = $identity.BootCompleted
        guestUptime = $guestUptime
    }

    $appApk = Join-Path $androidRoot "app\build\outputs\apk\debug\app-debug.apk"
    $testApk = Join-Path $androidRoot "app\build\outputs\apk\androidTest\debug\app-debug-androidTest.apk"
    if (-not (Test-Path -LiteralPath $appApk -PathType Leaf) -or
        -not (Test-Path -LiteralPath $testApk -PathType Leaf)) {
        throw "Both prebuilt debug APKs must exist. Build them separately before this script."
    }

    $sdkRoot = Split-Path -Parent (Split-Path -Parent $script:adbPath)
    $buildToolsRoot = Join-Path $sdkRoot "build-tools"
    $buildTools = Get-ChildItem -LiteralPath $buildToolsRoot -Directory |
        Where-Object { $_.Name -match "^\d+(\.\d+){1,2}$" } |
        Sort-Object { [version]$_.Name } -Descending |
        Select-Object -First 1
    if ($null -eq $buildTools) {
        throw "No installed Android Build Tools directory was found."
    }
    $aaptPath = Join-Path $buildTools.FullName "aapt.exe"
    $apksignerPath = Join-Path $buildTools.FullName "apksigner.bat"
    if (-not (Test-Path -LiteralPath $aaptPath -PathType Leaf) -or
        -not (Test-Path -LiteralPath $apksignerPath -PathType Leaf)) {
        throw "The selected Build Tools directory lacks aapt.exe or apksigner.bat."
    }

    $appIdentity = Get-ApkIdentity -ApkPath $appApk -AaptPath $aaptPath `
        -ApksignerPath $apksignerPath -Name "target-apk"
    $testIdentity = Get-ApkIdentity -ApkPath $testApk -AaptPath $aaptPath `
        -ApksignerPath $apksignerPath -Name "instrumentation-apk"
    if ($appIdentity.packageName -ne $expectedTargetPackage -or
        $testIdentity.packageName -ne $expectedTestPackage) {
        throw "APK package inspection did not match the expected target and instrumentation packages."
    }
    if ($appIdentity.certificateSha256 -ne $testIdentity.certificateSha256) {
        throw "Target and instrumentation APK signing certificates do not match."
    }
    $manifest = Invoke-CapturedProcess -Name "instrumentation-manifest-inspection" `
        -FilePath $aaptPath -Arguments @("dump", "xmltree", $testApk, "AndroidManifest.xml")
    $runnerPattern = "(?im)android:name[^\r\n]*" + [regex]::Escape($expectedRunner)
    $targetPattern = "(?im)android:targetPackage[^\r\n]*" +
        [regex]::Escape($expectedTargetPackage)
    if ($manifest.TimedOut -or $manifest.ExitCode -ne 0 -or
        $manifest.Stdout -notmatch $runnerPattern -or
        $manifest.Stdout -notmatch $targetPattern) {
        throw "Instrumentation manifest inspection did not confirm the expected runner and target."
    }
    $apkInspection = [pscustomobject]@{
        checkedUtc = [DateTime]::UtcNow.ToString("o")
        app = $appIdentity
        instrumentation = $testIdentity
        instrumentationRunner = $expectedRunner
        instrumentationClass = $expectedTestClass
    }
    Write-PreflightJsonEvidence -Path (Join-Path $script:outputDirectory "apk-inspection.json") `
        -InputObject $apkInspection -EvidenceDirectory $script:outputDirectory `
        -EvidenceRoot $script:evidenceRoot `
        -SensitiveValues $script:sensitiveValues
    Write-Event -Event "apk-inspection-accepted" -Name "prebuilt-apks" -Data @{
        appSha256 = $appIdentity.sha256
        instrumentationSha256 = $testIdentity.sha256
        packageNamesVerified = $true
        signaturesMatch = $true
    }

    if (-not $ConfirmOwnerApprovedPreflight) {
        Write-Event -Event "confirmation-required" -Name "install-and-instrumentation" -Data @{
            commandsExecuted = $false
        }
        Write-Output "Read-only identity and APK checks completed; installation and instrumentation were not run."
        Write-Output "Evidence: $script:outputDirectory"
        return
    }

    $script:approvedRunStarted = $true
    Save-HostSnapshot -Phase "start"
    Save-GuestLogcatDump -Phase "baseline"

    Invoke-TargetAdb -Name "install-target-apk" `
        -Arguments @("install", "-r", $appApk) | Out-Null
    Invoke-TargetAdb -Name "install-instrumentation-apk" `
        -Arguments @("install", "-r", $testApk) | Out-Null
    $runner = Invoke-TargetAdb -Name "run-isolation-preflight" `
        -Arguments @(
            "shell", "am", "instrument", "-w",
            "-e", "class", $expectedTestClass,
            "$expectedTestPackage/$expectedRunner"
        ) -TimeoutSeconds 900 -CaptureFailure
    Save-GuestLogcatDump -Phase "result"

    $safeRunnerText = Protect-PreflightText -Text (
        $runner.Stdout + "`n" + $runner.Stderr
    ) -SensitiveValues $script:sensitiveValues
    $testStarts = [regex]::Matches(
        $safeRunnerText,
        "(?m)^INSTRUMENTATION_STATUS_CODE:\s*1\s*$"
    ).Count
    $testEnds = [regex]::Matches(
        $safeRunnerText,
        "(?m)^INSTRUMENTATION_STATUS_CODE:\s*0\s*$"
    ).Count
    $testFailures = [regex]::Matches(
        $safeRunnerText,
        "(?m)^INSTRUMENTATION_STATUS_CODE:\s*-2\s*$"
    ).Count
    $passed = -not $runner.TimedOut -and $runner.ExitCode -eq 0 `
        -and $testStarts -eq 1 -and $testEnds -eq 1 `
        -and $testFailures -eq 0 `
        -and $safeRunnerText -match "(?m)^OK \(\s*1 test\)\s*$"
    $tests = $testStarts
    $failures = [int]($testFailures -gt 0)
    $errors = [int]($tests -ne 1 -or ($testEnds -ne 1 -and $testFailures -eq 0))
    $failureBody = [System.Security.SecurityElement]::Escape($safeRunnerText)
    $xmlResult = if ($passed) {
        "<testsuite name=`"$expectedTestClass`" tests=`"1`" failures=`"0`" errors=`"0`"><testcase classname=`"$expectedTestClass`" name=`"preflight`" /></testsuite>"
    } elseif ($failures -gt 0) {
        "<testsuite name=`"$expectedTestClass`" tests=`"$tests`" failures=`"$failures`" errors=`"$errors`"><testcase classname=`"$expectedTestClass`" name=`"preflight`"><failure message=`"Instrumentation assertion failed`">$failureBody</failure></testcase></testsuite>"
    } else {
        "<testsuite name=`"$expectedTestClass`" tests=`"$tests`" failures=`"$failures`" errors=`"1`"><testcase classname=`"$expectedTestClass`" name=`"preflight`"><error message=`"Instrumentation did not report one passing preflight`">$failureBody</error></testcase></testsuite>"
    }
    Write-PreflightTextEvidence -Path (
        Join-Path $script:outputDirectory "TEST-physical-preflight.xml"
    ) -Text $xmlResult -EvidenceDirectory $script:outputDirectory `
        -EvidenceRoot $script:evidenceRoot `
        -SensitiveValues $script:sensitiveValues
    $html = [pscustomobject]@{
        TestClass = $expectedTestClass
        Result = if ($passed) { "PASS" } else { "FAIL" }
        TestStarts = $testStarts
        TestEnds = $testEnds
        FailureEvents = $testFailures
        ADBExitCode = $runner.ExitCode
        RuntimeEvidence = $true
    } | ConvertTo-Html -Title "Physical Sync Isolation Preflight" `
        -PreContent "<h1>Physical Sync Isolation Preflight</h1>"
    Write-PreflightTextEvidence -Path (Join-Path $script:outputDirectory "index.html") `
        -Text $html -EvidenceDirectory $script:outputDirectory `
        -EvidenceRoot $script:evidenceRoot `
        -SensitiveValues $script:sensitiveValues
    Write-Event -Event "instrumentation-result" -Name "physical-isolation-preflight" -Data @{
        testClass = $expectedTestClass
        adbExitCode = $runner.ExitCode
        testStarts = $testStarts
        testEnds = $testEnds
        failureEvents = $testFailures
        passed = $passed
        xmlFile = "TEST-physical-preflight.xml"
        htmlFile = "index.html"
    }
    if (-not $passed) {
        throw "The physical isolation preflight did not report exactly one passing test."
    }
    Write-Output "Physical isolation preflight passed. No A-I scenario was selected."
    Write-Output "Evidence: $script:outputDirectory"
} catch {
    $script:failureMessage = Get-PreflightSafeErrorMessage `
        -Message $_.Exception.Message -SensitiveValues $script:sensitiveValues
    if ($null -ne $script:evidence) {
        try {
            Write-Event -Event "preflight-error" -Name "runner" -Data @{
                status = "ERROR"
                message = $script:failureMessage
            }
        } catch {
        }
    }
} finally {
    if ($script:approvedRunStarted) {
        try {
            Save-GuestLogcatDump -Phase "final"
        } catch {
        }
        try {
            Save-HostSnapshot -Phase "end"
        } catch {
        }
    }
}

if (-not [string]::IsNullOrEmpty($script:failureMessage)) {
    [Console]::Error.WriteLine("Physical preflight failed: $script:failureMessage")
    exit 1
}
