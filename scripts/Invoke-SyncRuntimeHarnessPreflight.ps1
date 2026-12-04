[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$AdbPath,

    [ValidateSet("Preflight", "Instrumentation")]
    [string]$Stage = "Preflight",

    [string]$BuildToolsPath,

    [switch]$ConfirmOwnerApprovedPreflight,

    [switch]$ConfirmOwnerApprovedInstrumentation
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$commonPath = Join-Path $PSScriptRoot "SyncRuntimeHarnessPreflight.Common.ps1"
. $commonPath

$contract = Get-HarnessContract
$script:authorizedSerial = $null
$script:sensitiveValues = @()
$script:commandIndex = 0
$script:adbPath = $null
$script:evidence = $null
$script:evidenceRoot = $null
$script:outputDirectory = $null
$script:eventLogPath = $null
$script:failureMessage = $null
$script:hostSnapshotStarted = $false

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
        [switch]$CaptureFailure,
        [bool]$PersistOutput = $true
    )

    $targetArguments = @("-s", $script:authorizedSerial) + @($Arguments)
    $result = Invoke-CapturedProcess -Name $Name -FilePath $script:adbPath `
        -Arguments $targetArguments -TimeoutSeconds $TimeoutSeconds `
        -PersistOutput $PersistOutput
    if (($result.TimedOut -or $result.ExitCode -ne 0) -and -not $CaptureFailure) {
        if ($result.TimedOut) {
            throw "$Name exceeded its $TimeoutSeconds second timeout."
        }
        throw "$Name failed with exit code $($result.ExitCode). See captured stdout/stderr."
    }
    return $result
}

function Resolve-HarnessBuildTools {
    param(
        [Parameter(Mandatory = $true)]
        [string]$AdbExecutablePath,
        [string]$RequestedBuildToolsPath
    )

    $candidates = @()
    if (-not [string]::IsNullOrWhiteSpace($RequestedBuildToolsPath)) {
        if (-not (Test-Path -LiteralPath $RequestedBuildToolsPath -PathType Container)) {
            throw "The requested Build Tools directory does not exist."
        }
        $candidates = @(Get-Item -LiteralPath $RequestedBuildToolsPath)
    } else {
        $sdkRoot = Split-Path -Parent (Split-Path -Parent $AdbExecutablePath)
        $buildToolsRoot = Join-Path $sdkRoot "build-tools"
        if (-not (Test-Path -LiteralPath $buildToolsRoot -PathType Container)) {
            throw "The Android Build Tools directory could not be derived from the ADB path."
        }
        $candidates = @(
            Get-ChildItem -LiteralPath $buildToolsRoot -Directory |
                Where-Object { $_.Name -match "^\d+(\.\d+){1,2}$" } |
                Sort-Object { [version]$_.Name } -Descending
        )
    }
    if ($candidates.Count -eq 0) {
        throw "No installed Android Build Tools directory was found."
    }
    $selected = $candidates[0]
    $aaptPath = Join-Path $selected.FullName "aapt.exe"
    $apksignerPath = Join-Path $selected.FullName "apksigner.bat"
    if (-not (Test-Path -LiteralPath $aaptPath -PathType Leaf) -or
        -not (Test-Path -LiteralPath $apksignerPath -PathType Leaf)) {
        throw "The selected Build Tools directory lacks aapt.exe or apksigner.bat."
    }
    return [pscustomobject]@{
        Directory = $selected.FullName
        AaptPath = $aaptPath
        ApksignerPath = $apksignerPath
    }
}

function Add-HarnessFailure {
    param(
        [Parameter(Mandatory = $true)]
        $Failures,
        [Parameter(Mandatory = $true)]
        [string]$Label,
        [Parameter(Mandatory = $true)]
        $Result
    )

    if (-not $Result.Accepted) {
        $Failures.Add((
            $Label + ": " + [string]::Join(", ", [string[]]$Result.Reasons)
        ))
    }
}

function Save-HostSnapshot {
    param([Parameter(Mandatory = $true)][string]$Phase)
    $snapshot = Get-HarnessHostSnapshot
    $snapshotPath = Join-Path $script:outputDirectory "host-$Phase.json"
    Write-PreflightJsonEvidence -Path $snapshotPath -InputObject $snapshot `
        -EvidenceDirectory $script:outputDirectory `
        -EvidenceRoot $script:evidenceRoot `
        -SensitiveValues $script:sensitiveValues
    Write-Event -Event "host-resource-snapshot" -Name $Phase -Data @{
        snapshotFile = [IO.Path]::GetFileName($snapshotPath)
        readiness = $snapshot.readiness
        thresholdEstablished = $snapshot.thresholdEstablished
    }
}

try {
    if (-not $ConfirmOwnerApprovedPreflight) {
        throw "Explicit owner approval is required before any physical preflight."
    }
    if ($Stage -eq "Instrumentation" -and
        -not $ConfirmOwnerApprovedInstrumentation) {
        throw "Explicit owner approval is required before harness instrumentation."
    }

    $repositoryRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..")).Path
    $androidRoot = Join-Path $repositoryRoot "android"
    $resolvedAdbPath = $AdbPath
    if ([string]::IsNullOrWhiteSpace($resolvedAdbPath)) {
        $localPropertiesPath = Join-Path $repositoryRoot "android\local.properties"
        if (-not (Test-Path -LiteralPath $localPropertiesPath -PathType Leaf)) {
            throw "An explicit valid ADB executable path is required."
        }
        $sdkDir = Get-Content -LiteralPath $localPropertiesPath |
            Where-Object { $_ -match "^sdk\.dir=" } |
            Select-Object -First 1
        if ([string]::IsNullOrWhiteSpace($sdkDir)) {
            throw "An explicit valid ADB executable path is required."
        }
        $sdkDir = ($sdkDir -replace "^sdk\.dir=", "")
        $sdkDir = $sdkDir.Replace("C\:", "C:")
        $resolvedAdbPath = Join-Path $sdkDir "platform-tools\adb.exe"
    }
    if (-not (Test-Path -LiteralPath $resolvedAdbPath -PathType Leaf)) {
        throw "An explicit valid ADB executable path is required."
    }
    $script:adbPath = (Resolve-Path -LiteralPath $resolvedAdbPath).Path
    $buildTools = Resolve-HarnessBuildTools -AdbExecutablePath $script:adbPath `
        -RequestedBuildToolsPath $BuildToolsPath

    $appApk = Get-HarnessCanonicalArtifactPath -RepositoryRoot $repositoryRoot `
        -Kind "Application"
    $testApk = Get-HarnessCanonicalArtifactPath -RepositoryRoot $repositoryRoot `
        -Kind "Instrumentation"
    $appMetadataPath = Get-HarnessCanonicalMetadataPath `
        -RepositoryRoot $repositoryRoot -Kind "Application"
    $testMetadataPath = Get-HarnessCanonicalMetadataPath `
        -RepositoryRoot $repositoryRoot -Kind "Instrumentation"
    if (-not (Test-Path -LiteralPath $appApk -PathType Leaf) -or
        -not (Test-Path -LiteralPath $testApk -PathType Leaf)) {
        throw "The canonical harness application and instrumentation APKs must exist."
    }

    $appMetadata = Read-HarnessOutputMetadata -Path $appMetadataPath
    $testMetadata = Read-HarnessOutputMetadata -Path $testMetadataPath
    $appIdentity = Get-HarnessApkIdentity -ApkPath $appApk `
        -AaptPath $buildTools.AaptPath `
        -ApksignerPath $buildTools.ApksignerPath -Name "harness-application"
    $testIdentity = Get-HarnessApkIdentity -ApkPath $testApk `
        -AaptPath $buildTools.AaptPath `
        -ApksignerPath $buildTools.ApksignerPath -Name "harness-instrumentation"
    $instrumentationManifest = Get-HarnessApkInstrumentationManifest `
        -ApkPath $testApk -AaptPath $buildTools.AaptPath

    $failures = New-Object System.Collections.Generic.List[string]
    Add-HarnessFailure -Failures $failures -Label "application-canonical-path" `
        -Result (Test-HarnessCanonicalArtifactPath -RepositoryRoot $repositoryRoot `
            -Kind "Application" -Path $appApk)
    Add-HarnessFailure -Failures $failures -Label "instrumentation-canonical-path" `
        -Result (Test-HarnessCanonicalArtifactPath -RepositoryRoot $repositoryRoot `
            -Kind "Instrumentation" -Path $testApk)
    Add-HarnessFailure -Failures $failures -Label "application-metadata" `
        -Result (Test-HarnessMetadataIdentity -Kind "Application" `
            -MetadataApplicationId $appMetadata.ApplicationId `
            -MetadataVariantName $appMetadata.VariantName `
            -MetadataOutputFile $appMetadata.OutputFile `
            -ActualFileName $appIdentity.fileName)
    Add-HarnessFailure -Failures $failures -Label "instrumentation-metadata" `
        -Result (Test-HarnessMetadataIdentity -Kind "Instrumentation" `
            -MetadataApplicationId $testMetadata.ApplicationId `
            -MetadataVariantName $testMetadata.VariantName `
            -MetadataOutputFile $testMetadata.OutputFile `
            -ActualFileName $testIdentity.fileName)
    Add-HarnessFailure -Failures $failures -Label "application-artifact" `
        -Result (Test-HarnessArtifactFile -Kind "Application" -Path $appIdentity.path `
            -FileName $appIdentity.fileName -Length $appIdentity.length `
            -Sha256 $appIdentity.sha256)
    Add-HarnessFailure -Failures $failures -Label "instrumentation-artifact" `
        -Result (Test-HarnessArtifactFile -Kind "Instrumentation" `
            -Path $testIdentity.path -FileName $testIdentity.fileName `
            -Length $testIdentity.length -Sha256 $testIdentity.sha256)
    $pairResult = Test-HarnessArtifactPair `
        -AppPackageName $appIdentity.packageName `
        -TestPackageName $testIdentity.packageName `
        -AppVariantName $appMetadata.VariantName `
        -TestVariantName $testMetadata.VariantName `
        -AppCertificateSha256 $appIdentity.certificateSha256 `
        -TestCertificateSha256 $testIdentity.certificateSha256 `
        -TestTargetPackage $instrumentationManifest.TargetPackage `
        -InstrumentationRunner $instrumentationManifest.Name
    Add-HarnessFailure -Failures $failures -Label "artifact-pair" -Result $pairResult
    Add-HarnessFailure -Failures $failures -Label "artifact-freshness" `
        -Result (Test-HarnessArtifactFreshness `
            -AppLastWriteUtc $appIdentity.lastWriteUtc `
            -TestLastWriteUtc $testIdentity.lastWriteUtc `
            -NowUtc ([DateTime]::UtcNow))
    Add-HarnessFailure -Failures $failures -Label "instrumentation-manifest" `
        -Result (Test-HarnessInstrumentationManifest `
            -InstrumentationPackage $testIdentity.packageName `
            -TargetPackage $instrumentationManifest.TargetPackage `
            -RunnerClass $instrumentationManifest.Name `
            -TestClass $contract.InstrumentationClass)

    $harnessMergedManifest = Read-HarnessMergedManifestText `
        -RepositoryRoot $repositoryRoot -Kind "Harness"
    $harnessTestMergedManifest = Read-HarnessMergedManifestText `
        -RepositoryRoot $repositoryRoot -Kind "HarnessTest"
    $debugMergedManifest = Read-HarnessMergedManifestText `
        -RepositoryRoot $repositoryRoot -Kind "Debug"
    Add-HarnessFailure -Failures $failures -Label "harness-merged-manifest" `
        -Result (Test-HarnessMergedManifestText -Text $harnessMergedManifest)
    Add-HarnessFailure -Failures $failures -Label "harness-test-merged-manifest" `
        -Result (Test-HarnessTestMergedManifestText -Text $harnessTestMergedManifest)
    Add-HarnessFailure -Failures $failures -Label "debug-production-manifest" `
        -Result (Test-ProductionMergedManifestText -Text $debugMergedManifest)

    $productionSourceManifestPath = Join-Path $androidRoot `
        "app\src\main\AndroidManifest.xml"
    if (-not (Test-Path -LiteralPath $productionSourceManifestPath -PathType Leaf)) {
        throw "The production source manifest is missing."
    }
    $productionSourceManifest = Get-Content -LiteralPath $productionSourceManifestPath -Raw
    $productionSourceHash = (
        Get-FileHash -LiteralPath $productionSourceManifestPath -Algorithm SHA256
    ).Hash
    Add-HarnessFailure -Failures $failures -Label "production-source-manifest" `
        -Result (Test-ProductionSourceManifest -Text $productionSourceManifest `
            -Sha256 $productionSourceHash)

    $buildGradlePath = Join-Path $androidRoot "app\build.gradle.kts"
    if (-not (Test-Path -LiteralPath $buildGradlePath -PathType Leaf)) {
        throw "The app build.gradle.kts file is missing."
    }
    $buildGradleText = Get-Content -LiteralPath $buildGradlePath -Raw
    Add-HarnessFailure -Failures $failures -Label "harness-build-configuration" `
        -Result (Test-HarnessBuildConfiguration -Text $buildGradleText)

    if ($failures.Count -gt 0) {
        throw "Harness artifact validation failed: $([string]::Join(' | ', $failures))"
    }

    $plan = Get-HarnessStagePlan -Stage $Stage -OwnerApproved
    if (-not $plan.Accepted) {
        throw "Harness stage planning was rejected: $($plan.Reason)"
    }

    $script:evidence = Initialize-PreflightEvidenceDirectory `
        -RepositoryRoot $repositoryRoot
    $script:evidenceRoot = $script:evidence.EvidenceRoot
    $script:outputDirectory = $script:evidence.OutputDirectory
    $script:eventLogPath = $script:evidence.EventLogPath

    Write-Event -Event "harness-preflight-start" -Name "sync-runtime-harness" -Data @{
        stage = $Stage
        evidenceRoot = $script:evidenceRoot
        attemptDirectory = [IO.Path]::GetFileName($script:outputDirectory)
        deviceAlias = $script:evidence.DeviceAlias
        applicationId = $contract.ApplicationId
        instrumentationPackage = $contract.TestApplicationId
        instrumentationClass = $contract.InstrumentationClass
        serialRedactionEnabled = $true
        preflightOnly = ($Stage -eq "Preflight")
    }

    $artifactEvidence = [pscustomobject]@{
        checkedUtc = [DateTime]::UtcNow.ToString("o")
        stage = $Stage
        application = [pscustomobject]@{
            path = $appIdentity.path
            fileName = $appIdentity.fileName
            length = $appIdentity.length
            sha256 = $appIdentity.sha256
            packageName = $appIdentity.packageName
            variantName = $appMetadata.VariantName
            certificateSha256 = $appIdentity.certificateSha256
            artifactType = "application-apk"
        }
        instrumentation = [pscustomobject]@{
            path = $testIdentity.path
            fileName = $testIdentity.fileName
            length = $testIdentity.length
            sha256 = $testIdentity.sha256
            packageName = $testIdentity.packageName
            variantName = $testMetadata.VariantName
            certificateSha256 = $testIdentity.certificateSha256
            artifactType = "instrumentation-apk"
            targetPackage = $instrumentationManifest.TargetPackage
            runnerClass = $instrumentationManifest.Name
            instrumentationClass = $contract.InstrumentationClass
        }
        pairAccepted = $true
        freshnessAccepted = $true
        harnessMergedManifestAccepted = $true
        harnessTestMergedManifestAccepted = $true
        productionMergedManifestAccepted = $true
        productionSourceManifestAccepted = $true
        buildConfigurationAccepted = $true
    }
    Write-PreflightJsonEvidence -Path (
        Join-Path $script:outputDirectory "artifact-verification.json"
    ) -InputObject $artifactEvidence -EvidenceDirectory $script:outputDirectory `
        -EvidenceRoot $script:evidenceRoot `
        -SensitiveValues $script:sensitiveValues
    Write-Event -Event "artifact-verification-accepted" `
        -Name "sync-runtime-harness" -Data @{
            applicationSha256 = $appIdentity.sha256
            instrumentationSha256 = $testIdentity.sha256
            applicationPackage = $appIdentity.packageName
            instrumentationTarget = $instrumentationManifest.TargetPackage
            instrumentationClass = $contract.InstrumentationClass
            certificatePinned = $true
        }

    Save-HostSnapshot -Phase "start"
    $script:hostSnapshotStarted = $true

    $observedProperties = @{}
    $identityValidated = $false
    $identity = $null
    $propertyCount = 0
    $inventory = $null
    $instrumentationResult = $null

    foreach ($command in $plan.Commands) {
        $arguments = @($command.Arguments)
        for ($index = 0; $index -lt $arguments.Count; $index++) {
            if ($arguments[$index] -eq "{HARNESS_APPLICATION_APK}") {
                $arguments[$index] = $appApk
            } elseif ($arguments[$index] -eq "{HARNESS_INSTRUMENTATION_APK}") {
                $arguments[$index] = $testApk
            }
        }

        if ($command.Name -like "install-*" -and -not $identityValidated) {
            throw "The selected device identity must be accepted before installation."
        }

        if ($command.TargetDevice) {
            $result = Invoke-TargetAdb -Name $command.Name -Arguments $arguments `
                -TimeoutSeconds $command.TimeoutSeconds `
                -CaptureFailure:$command.LaunchesInstrumentation `
                -PersistOutput $true
        } else {
            $result = Invoke-CapturedProcess -Name $command.Name `
                -FilePath $script:adbPath -Arguments $arguments `
                -TimeoutSeconds $command.TimeoutSeconds -PersistOutput $false
        }

        if ($command.Name -eq "inventory") {
            if ($result.TimedOut) {
                throw "ADB device inventory exceeded its timeout."
            }
            if ($result.ExitCode -ne 0) {
                throw "ADB device inventory failed with exit code $($result.ExitCode)."
            }
            $inventory = Read-AdbDeviceInventory -Stdout $result.Stdout
            $result.Stdout = ""
            $result.Stderr = ""
            if ($inventory.Accepted) {
                $script:authorizedSerial = $inventory.DiscoveredSerial
                $script:sensitiveValues = @($script:authorizedSerial)
            }
            Write-PreflightJsonEvidence -Path (
                Join-Path $script:outputDirectory "device-inventory-summary.json"
            ) -InputObject $inventory -EvidenceDirectory $script:outputDirectory `
                -EvidenceRoot $script:evidenceRoot `
                -SensitiveValues $script:sensitiveValues
            if (-not $inventory.Accepted) {
                Write-Event -Event "adb-inventory-rejected" -Name "selected-device" `
                    -Data @{
                        reasonCode = $inventory.ReasonCode
                        listedDeviceCount = $inventory.ListedDeviceCount
                        exactlyOneDevice = $inventory.ExactlyOneDevice
                    }
                throw "ADB device inventory rejected: $($inventory.Reason)"
            }
            Write-Event -Event "adb-inventory-accepted" -Name "selected-device" `
                -Data @{
                    listedDeviceCount = $inventory.ListedDeviceCount
                    exactlyOneAuthorizedDevice = $inventory.ExactlyOneAuthorizedDevice
                    state = $inventory.State
                    transport = $inventory.Transport
                    usbTransportVerified = $inventory.UsbTransportVerified
                    deviceAlias = $inventory.DeviceAlias
                }
        } elseif ($command.Name -like "property-*") {
            $observedProperties[$command.Name] = $result.Stdout.Trim()
            $propertyCount++
            if ($propertyCount -eq 5 -and -not $identityValidated) {
                $identity = Test-PhysicalDeviceIdentity `
                    -Manufacturer $observedProperties["property-ro-product-manufacturer"] `
                    -Model $observedProperties["property-ro-product-model"] `
                    -AndroidRelease $observedProperties["property-ro-build-version-release"] `
                    -ApiLevel $observedProperties["property-ro-build-version-sdk"] `
                    -BootCompleted $observedProperties["property-sys-boot-completed"]
                Write-PreflightJsonEvidence -Path (
                    Join-Path $script:outputDirectory "device-identity.json"
                ) -InputObject $identity -EvidenceDirectory $script:outputDirectory `
                    -EvidenceRoot $script:evidenceRoot `
                    -SensitiveValues $script:sensitiveValues
                if (-not $identity.Accepted) {
                    Write-Event -Event "device-identity-rejected" `
                        -Name "selected-device" -Data @{
                            reasons = $identity.Reasons
                            manufacturer = $identity.Manufacturer
                            model = $identity.Model
                            androidRelease = $identity.AndroidRelease
                            apiLevel = $identity.ApiLevel
                            bootCompleted = $identity.BootCompleted
                        }
                    throw "The selected device did not match TECNO KM7 Android 15 API 35: $($identity.Reasons -join ', ')."
                }
                Write-Event -Event "device-identity-accepted" `
                    -Name "TECNO-KM7-Android-15-API-35" -Data @{
                        manufacturer = $identity.Manufacturer
                        model = $identity.Model
                        androidRelease = $identity.AndroidRelease
                        apiLevel = $identity.ApiLevel
                        bootCompleted = $identity.BootCompleted
                    }
                $identityValidated = $true
            }
        } elseif ($command.Name -eq "instrument-harness-preflight") {
            $instrumentationResult = $result
        }
    }

    if (-not $identityValidated) {
        throw "The selected device identity was not fully validated."
    }

    if ($Stage -eq "Preflight") {
        $summary = [pscustomobject]@{
            checkedUtc = [DateTime]::UtcNow.ToString("o")
            stage = "Preflight"
            applicationId = $contract.ApplicationId
            instrumentationPackage = $contract.TestApplicationId
            instrumentationClass = $contract.InstrumentationClass
            deviceAlias = $script:evidence.DeviceAlias
            deviceIdentityAccepted = $true
            usbTransportVerified = $true
            instrumentationLaunched = $false
            apksInstalled = $false
            hostReadiness = "UNVERIFIED"
            scenariosExecuted = @()
        }
        Write-PreflightJsonEvidence -Path (
            Join-Path $script:outputDirectory "preflight-summary.json"
        ) -InputObject $summary -EvidenceDirectory $script:outputDirectory `
            -EvidenceRoot $script:evidenceRoot `
            -SensitiveValues $script:sensitiveValues
        Write-Event -Event "preflight-complete" -Name "sync-runtime-harness" `
            -Data @{
                stage = "Preflight"
                instrumentationLaunched = $false
                apksInstalled = $false
                hostReadiness = "UNVERIFIED"
            }
        Write-Output "Harness preflight passed; no APK was installed and no instrumentation was launched."
        Write-Output "Evidence: $script:outputDirectory"
        return
    }

    if ($null -eq $instrumentationResult) {
        throw "The harness instrumentation command did not run."
    }
    $safeRunnerText = Protect-PreflightText -Text (
        $instrumentationResult.Stdout + "`n" + $instrumentationResult.Stderr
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
    $passed = -not $instrumentationResult.TimedOut -and
        $instrumentationResult.ExitCode -eq 0 -and
        $testStarts -eq 1 -and $testEnds -eq 1 -and
        $testFailures -eq 0 -and
        $safeRunnerText -match "(?m)^OK \(\s*1 test\)\s*$"
    $tests = $testStarts
    $failuresCount = [int]($testFailures -gt 0)
    $errors = [int]($tests -ne 1 -or ($testEnds -ne 1 -and $testFailures -eq 0))
    $failureBody = [System.Security.SecurityElement]::Escape($safeRunnerText)
    $xmlResult = if ($passed) {
        "<testsuite name=`"$contract.InstrumentationClass`" tests=`"1`" failures=`"0`" errors=`"0`"><testcase classname=`"$contract.InstrumentationClass`" name=`"harness-preflight`" /></testsuite>"
    } elseif ($failuresCount -gt 0) {
        "<testsuite name=`"$contract.InstrumentationClass`" tests=`"$tests`" failures=`"$failuresCount`" errors=`"$errors`"><testcase classname=`"$contract.InstrumentationClass`" name=`"harness-preflight`"><failure message=`"Instrumentation assertion failed`">$failureBody</failure></testcase></testsuite>"
    } else {
        "<testsuite name=`"$contract.InstrumentationClass`" tests=`"$tests`" failures=`"$failuresCount`" errors=`"1`"><testcase classname=`"$contract.InstrumentationClass`" name=`"harness-preflight`"><error message=`"Instrumentation did not report one passing preflight`">$failureBody</error></testcase></testsuite>"
    }
    Write-PreflightTextEvidence -Path (
        Join-Path $script:outputDirectory "TEST-harness-preflight.xml"
    ) -Text $xmlResult -EvidenceDirectory $script:outputDirectory `
        -EvidenceRoot $script:evidenceRoot `
        -SensitiveValues $script:sensitiveValues
    $summary = [pscustomobject]@{
        checkedUtc = [DateTime]::UtcNow.ToString("o")
        stage = "Instrumentation"
        applicationId = $contract.ApplicationId
        instrumentationPackage = $contract.TestApplicationId
        instrumentationClass = $contract.InstrumentationClass
        adbExitCode = $instrumentationResult.ExitCode
        testStarts = $testStarts
        testEnds = $testEnds
        failureEvents = $testFailures
        passed = $passed
        deviceAlias = $script:evidence.DeviceAlias
        hostReadiness = "UNVERIFIED"
        scenariosExecuted = @()
    }
    Write-PreflightJsonEvidence -Path (
        Join-Path $script:outputDirectory "instrumentation-result.json"
    ) -InputObject $summary -EvidenceDirectory $script:outputDirectory `
        -EvidenceRoot $script:evidenceRoot `
        -SensitiveValues $script:sensitiveValues
    Write-Event -Event "instrumentation-result" `
        -Name "sync-runtime-harness" -Data @{
            instrumentationClass = $contract.InstrumentationClass
            adbExitCode = $instrumentationResult.ExitCode
            testStarts = $testStarts
            testEnds = $testEnds
            failureEvents = $testFailures
            passed = $passed
        }
    if (-not $passed) {
        throw "The harness instrumentation preflight did not report exactly one passing test."
    }
    Write-Output "Harness instrumentation preflight passed. No A-I scenario was selected."
    Write-Output "Evidence: $script:outputDirectory"
} catch {
    $script:failureMessage = Get-PreflightSafeErrorMessage `
        -Message $_.Exception.Message -SensitiveValues $script:sensitiveValues
    if ($null -ne $script:evidence) {
        try {
            Write-Event -Event "harness-preflight-error" -Name "runner" -Data @{
                status = "ERROR"
                message = $script:failureMessage
            }
        } catch {
        }
    }
} finally {
    if ($script:hostSnapshotStarted) {
        try {
            Save-HostSnapshot -Phase "end"
        } catch {
        }
    }
}

if (-not [string]::IsNullOrEmpty($script:failureMessage)) {
    [Console]::Error.WriteLine(
        "Harness preflight failed: $script:failureMessage"
    )
    exit 1
}
