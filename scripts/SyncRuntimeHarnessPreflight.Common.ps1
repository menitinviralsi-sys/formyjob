# TUNTAS sync runtime harness preflight helpers.
#
# This module is dedicated to the isolated `syncRuntimeHarness` variant. It
# never invokes ADB and never falls back to the normal TUNTAS debug application.
# The deterministic validators are shared by the harness runner and its static
# tests so that package, variant, certificate, manifest, and pair rejection
# rules have a single implementation.

Set-StrictMode -Version Latest

$harnessCommonPath = Join-Path $PSScriptRoot "PhysicalPreflight.Common.ps1"
. $harnessCommonPath

$script:HarnessApplicationId = "id.mfahmifauzy.tuntas.syncruntimeharness"
$script:HarnessTestApplicationId = "id.mfahmifauzy.tuntas.syncruntimeharness.test"
$script:HarnessVariantName = "syncRuntimeHarness"
$script:HarnessTestVariantName = "syncRuntimeHarnessAndroidTest"
$script:HarnessApplicationClass =
    "id.mfahmifauzy.tuntas.harness.SyncRuntimeHarnessApplication"
$script:HarnessInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
$script:HarnessInstrumentationClass =
    "id.mfahmifauzy.tuntas.data.sync.SyncRuntimeHarnessIsolationPreflightInstrumentedTest"
$script:NormalDebugApplicationId = "id.mfahmifauzy.tuntas"
$script:NormalDebugTestApplicationId = "id.mfahmifauzy.tuntas.test"
$script:ProductionApplicationClass = "id.mfahmifauzy.tuntas.TuntasApplication"
$script:ExpectedSigningCertificateSha256 =
    "02808bd2c499789a9be8d8c8090ec1328320be1583491c4a62d4b0b9ee5d36e7"
$script:ExpectedProductionManifestSha256 =
    "B6CA5749F0CA017216771F9751E678963F1F0BA597630F409A49BB7E203F7F39"
$script:HarnessAppApkRelativePath =
    "android\app\build\outputs\apk\syncRuntimeHarness\app-syncRuntimeHarness.apk"
$script:HarnessTestApkRelativePath =
    "android\app\build\outputs\apk\androidTest\syncRuntimeHarness\app-syncRuntimeHarness-androidTest.apk"
$script:HarnessAppMetadataRelativePath =
    "android\app\build\outputs\apk\syncRuntimeHarness\output-metadata.json"
$script:HarnessTestMetadataRelativePath =
    "android\app\build\outputs\apk\androidTest\syncRuntimeHarness\output-metadata.json"
$script:HarnessAppApkFileName = "app-syncRuntimeHarness.apk"
$script:HarnessTestApkFileName = "app-syncRuntimeHarness-androidTest.apk"
$script:MaximumArtifactAgeHours = 24
$script:MaximumPairSkewMinutes = 120

function Get-HarnessContract {
    return [pscustomobject]@{
        ApplicationId = $script:HarnessApplicationId
        TestApplicationId = $script:HarnessTestApplicationId
        VariantName = $script:HarnessVariantName
        TestVariantName = $script:HarnessTestVariantName
        ApplicationClass = $script:HarnessApplicationClass
        InstrumentationRunner = $script:HarnessInstrumentationRunner
        InstrumentationClass = $script:HarnessInstrumentationClass
        NormalDebugApplicationId = $script:NormalDebugApplicationId
        NormalDebugTestApplicationId = $script:NormalDebugTestApplicationId
        ProductionApplicationClass = $script:ProductionApplicationClass
        ExpectedSigningCertificateSha256 = $script:ExpectedSigningCertificateSha256
        ExpectedProductionManifestSha256 = $script:ExpectedProductionManifestSha256
        AppApkRelativePath = $script:HarnessAppApkRelativePath
        TestApkRelativePath = $script:HarnessTestApkRelativePath
        AppMetadataRelativePath = $script:HarnessAppMetadataRelativePath
        TestMetadataRelativePath = $script:HarnessTestMetadataRelativePath
        AppApkFileName = $script:HarnessAppApkFileName
        TestApkFileName = $script:HarnessTestApkFileName
        EvidenceRootRelativePath = $script:ApprovedEvidenceRelativePath
        DeviceAlias = $script:DeviceAlias
        MaximumArtifactAgeHours = $script:MaximumArtifactAgeHours
        MaximumPairSkewMinutes = $script:MaximumPairSkewMinutes
    }
}

function Get-HarnessCanonicalArtifactPath {
    param(
        [Parameter(Mandatory = $true)]
        [string]$RepositoryRoot,
        [Parameter(Mandatory = $true)]
        [ValidateSet("Application", "Instrumentation")]
        [string]$Kind
    )

    $relative = if ($Kind -eq "Application") {
        $script:HarnessAppApkRelativePath
    } else {
        $script:HarnessTestApkRelativePath
    }
    return Get-PreflightFullPath -Path (Join-Path $RepositoryRoot $relative)
}

function Get-HarnessCanonicalMetadataPath {
    param(
        [Parameter(Mandatory = $true)]
        [string]$RepositoryRoot,
        [Parameter(Mandatory = $true)]
        [ValidateSet("Application", "Instrumentation")]
        [string]$Kind
    )

    $relative = if ($Kind -eq "Application") {
        $script:HarnessAppMetadataRelativePath
    } else {
        $script:HarnessTestMetadataRelativePath
    }
    return Get-PreflightFullPath -Path (Join-Path $RepositoryRoot $relative)
}

function Test-HarnessCanonicalArtifactPath {
    param(
        [Parameter(Mandatory = $true)]
        [string]$RepositoryRoot,
        [Parameter(Mandatory = $true)]
        [ValidateSet("Application", "Instrumentation")]
        [string]$Kind,
        [AllowNull()]
        [string]$Path
    )

    if ([string]::IsNullOrWhiteSpace($Path)) {
        return [pscustomobject]@{
            Accepted = $false
            Reasons = [string[]]@("MISSING_PATH")
            ExpectedPath = Get-HarnessCanonicalArtifactPath -RepositoryRoot $RepositoryRoot `
                -Kind $Kind
        }
    }
    $expected = Get-HarnessCanonicalArtifactPath -RepositoryRoot $RepositoryRoot -Kind $Kind
    $actual = Get-PreflightFullPath -Path $Path
    $accepted = [string]::Equals($actual, $expected, [StringComparison]::OrdinalIgnoreCase)
    return [pscustomobject]@{
        Accepted = $accepted
        Reasons = [string[]]$(if ($accepted) { @() } else { @("NON_CANONICAL_PATH") })
        ExpectedPath = $expected
        ActualPath = $actual
    }
}

function Test-HarnessApplicationIdentity {
    param(
        [AllowNull()]
        [string]$PackageName,
        [AllowNull()]
        [string]$VariantName
    )

    $reasons = New-Object System.Collections.Generic.List[string]
    if ([string]::IsNullOrWhiteSpace($PackageName)) {
        $reasons.Add("MISSING_PACKAGE")
    } elseif ([string]::Equals(
            $PackageName,
            $script:NormalDebugApplicationId,
            [StringComparison]::Ordinal) -or
        [string]::Equals(
            $PackageName,
            $script:NormalDebugTestApplicationId,
            [StringComparison]::Ordinal)) {
        $reasons.Add("NORMAL_DEBUG_IDENTITY")
    } elseif (-not [string]::Equals(
            $PackageName,
            $script:HarnessApplicationId,
            [StringComparison]::Ordinal)) {
        $reasons.Add("APPLICATION_ID")
    }
    if ([string]::IsNullOrWhiteSpace($VariantName)) {
        $reasons.Add("MISSING_VARIANT")
    } elseif (-not [string]::Equals(
            $VariantName,
            $script:HarnessVariantName,
            [StringComparison]::Ordinal)) {
        $reasons.Add("VARIANT")
    }

    return [pscustomobject]@{
        Accepted = ($reasons.Count -eq 0)
        Reasons = [string[]]$reasons.ToArray()
        PackageName = $PackageName
        VariantName = $VariantName
        ExpectedApplicationId = $script:HarnessApplicationId
        ExpectedVariantName = $script:HarnessVariantName
    }
}

function Test-HarnessMetadataIdentity {
    param(
        [Parameter(Mandatory = $true)]
        [ValidateSet("Application", "Instrumentation")]
        [string]$Kind,
        [AllowNull()]
        [string]$MetadataApplicationId,
        [AllowNull()]
        [string]$MetadataVariantName,
        [AllowNull()]
        [string]$MetadataOutputFile,
        [AllowNull()]
        [string]$ActualFileName
    )

    $expectedApplicationId = if ($Kind -eq "Application") {
        $script:HarnessApplicationId
    } else {
        $script:HarnessTestApplicationId
    }
    $expectedVariantName = if ($Kind -eq "Application") {
        $script:HarnessVariantName
    } else {
        $script:HarnessTestVariantName
    }
    $expectedOutputFile = if ($Kind -eq "Application") {
        $script:HarnessAppApkFileName
    } else {
        $script:HarnessTestApkFileName
    }

    $reasons = New-Object System.Collections.Generic.List[string]
    if ([string]::IsNullOrWhiteSpace($MetadataApplicationId)) {
        $reasons.Add("MISSING_METADATA_APPLICATION_ID")
    } elseif ([string]::Equals(
            $MetadataApplicationId,
            $script:NormalDebugApplicationId,
            [StringComparison]::Ordinal) -or
        [string]::Equals(
            $MetadataApplicationId,
            $script:NormalDebugTestApplicationId,
            [StringComparison]::Ordinal)) {
        $reasons.Add("NORMAL_DEBUG_IDENTITY")
    } elseif (-not [string]::Equals(
            $MetadataApplicationId,
            $expectedApplicationId,
            [StringComparison]::Ordinal)) {
        $reasons.Add("METADATA_APPLICATION_ID")
    }
    if ([string]::IsNullOrWhiteSpace($MetadataVariantName)) {
        $reasons.Add("MISSING_METADATA_VARIANT")
    } elseif (-not [string]::Equals(
            $MetadataVariantName,
            $expectedVariantName,
            [StringComparison]::Ordinal)) {
        $reasons.Add("METADATA_VARIANT")
    }
    if ([string]::IsNullOrWhiteSpace($MetadataOutputFile)) {
        $reasons.Add("MISSING_OUTPUT_FILE")
    } elseif (-not [string]::Equals(
            [IO.Path]::GetFileName($MetadataOutputFile),
            $MetadataOutputFile,
            [StringComparison]::Ordinal)) {
        $reasons.Add("OUTPUT_FILE_PATH")
    } elseif (-not [string]::Equals(
            $MetadataOutputFile,
            $expectedOutputFile,
            [StringComparison]::Ordinal)) {
        $reasons.Add("OUTPUT_FILE")
    }
    if (-not [string]::IsNullOrWhiteSpace($ActualFileName) -and
        -not [string]::Equals(
            $ActualFileName,
            $expectedOutputFile,
            [StringComparison]::Ordinal)) {
        $reasons.Add("ACTUAL_FILE_NAME")
    }

    return [pscustomobject]@{
        Accepted = ($reasons.Count -eq 0)
        Reasons = [string[]]$reasons.ToArray()
        Kind = $Kind
        ExpectedApplicationId = $expectedApplicationId
        ExpectedVariantName = $expectedVariantName
        ExpectedOutputFile = $expectedOutputFile
        MetadataApplicationId = $MetadataApplicationId
        MetadataVariantName = $MetadataVariantName
        MetadataOutputFile = $MetadataOutputFile
    }
}

function Read-HarnessOutputMetadata {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path
    )

    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) {
        throw "The harness output metadata file is missing."
    }
    try {
        $metadata = Get-Content -LiteralPath $Path -Raw | ConvertFrom-Json
    } catch {
        throw "The harness output metadata file is not valid JSON."
    }
    if ($null -eq $metadata -or
        -not ($metadata.PSObject.Properties.Name -contains "applicationId") -or
        -not ($metadata.PSObject.Properties.Name -contains "variantName") -or
        -not ($metadata.PSObject.Properties.Name -contains "elements")) {
        throw "The harness output metadata file lacks required fields."
    }
    if ($null -eq $metadata.artifactType -or
        -not ($metadata.artifactType.PSObject.Properties.Name -contains "type") -or
        -not [string]::Equals(
            [string]$metadata.artifactType.type,
            "APK",
            [StringComparison]::Ordinal)) {
        throw "The harness output metadata does not describe an APK artifact."
    }
    $elements = @($metadata.elements)
    if ($elements.Count -ne 1) {
        throw "The harness output metadata must describe exactly one APK output."
    }
    if ($null -eq $elements[0] -or
        -not ($elements[0].PSObject.Properties.Name -contains "outputFile") -or
        [string]::IsNullOrWhiteSpace([string]$elements[0].outputFile)) {
        throw "The harness output metadata lacks an output file name."
    }

    return [pscustomobject]@{
        Path = Get-PreflightFullPath -Path $Path
        ApplicationId = [string]$metadata.applicationId
        VariantName = [string]$metadata.variantName
        OutputFile = [string]$elements[0].outputFile
        ElementCount = $elements.Count
    }
}

function Test-HarnessArtifactFile {
    param(
        [Parameter(Mandatory = $true)]
        [ValidateSet("Application", "Instrumentation")]
        [string]$Kind,
        [AllowNull()]
        [string]$Path,
        [AllowNull()]
        [string]$FileName,
        [long]$Length = 0,
        [AllowNull()]
        [string]$Sha256
    )

    $expectedFileName = if ($Kind -eq "Application") {
        $script:HarnessAppApkFileName
    } else {
        $script:HarnessTestApkFileName
    }
    $reasons = New-Object System.Collections.Generic.List[string]
    if ([string]::IsNullOrWhiteSpace($Path)) {
        $reasons.Add("MISSING_PATH")
    } elseif (-not [string]::Equals(
            [IO.Path]::GetExtension($Path),
            ".apk",
            [StringComparison]::OrdinalIgnoreCase)) {
        $reasons.Add("NOT_AN_APK")
    }
    if ([string]::IsNullOrWhiteSpace($FileName)) {
        $reasons.Add("MISSING_FILE_NAME")
    } elseif ([string]::Equals(
            $FileName,
            "app-debug.apk",
            [StringComparison]::OrdinalIgnoreCase)) {
        $reasons.Add("NORMAL_DEBUG_APK")
    } elseif (-not [string]::Equals(
            $FileName,
            $expectedFileName,
            [StringComparison]::Ordinal)) {
        $reasons.Add("UNEXPECTED_FILE_NAME")
    }
    if ($Length -le 0) {
        $reasons.Add("EMPTY_ARTIFACT")
    }
    if ([string]::IsNullOrWhiteSpace($Sha256) -or
        $Sha256 -notmatch "^[0-9A-Fa-f]{64}$") {
        $reasons.Add("INVALID_SHA256")
    }

    return [pscustomobject]@{
        Accepted = ($reasons.Count -eq 0)
        Reasons = [string[]]$reasons.ToArray()
        Kind = $Kind
        ExpectedFileName = $expectedFileName
        Path = $Path
        FileName = $FileName
        Length = $Length
        Sha256 = $Sha256
    }
}

function Test-HarnessArtifactPair {
    param(
        [AllowNull()]
        [string]$AppPackageName,
        [AllowNull()]
        [string]$TestPackageName,
        [AllowNull()]
        [string]$AppVariantName,
        [AllowNull()]
        [string]$TestVariantName,
        [AllowNull()]
        [string]$AppCertificateSha256,
        [AllowNull()]
        [string]$TestCertificateSha256,
        [AllowNull()]
        [string]$TestTargetPackage,
        [AllowNull()]
        [string]$InstrumentationRunner,
        [string]$ExpectedCertificateSha256 = $script:ExpectedSigningCertificateSha256
    )

    $reasons = New-Object System.Collections.Generic.List[string]

    if ([string]::IsNullOrWhiteSpace($AppPackageName)) {
        $reasons.Add("MISSING_APP_PACKAGE")
    } elseif ([string]::Equals(
            $AppPackageName,
            $script:NormalDebugApplicationId,
            [StringComparison]::Ordinal) -or
        [string]::Equals(
            $AppPackageName,
            $script:NormalDebugTestApplicationId,
            [StringComparison]::Ordinal)) {
        $reasons.Add("NORMAL_DEBUG_APK")
    } elseif (-not [string]::Equals(
            $AppPackageName,
            $script:HarnessApplicationId,
            [StringComparison]::Ordinal)) {
        $reasons.Add("APP_PACKAGE")
    }

    if ([string]::IsNullOrWhiteSpace($TestPackageName)) {
        $reasons.Add("MISSING_TEST_PACKAGE")
    } elseif ([string]::Equals(
            $TestPackageName,
            $script:NormalDebugApplicationId,
            [StringComparison]::Ordinal) -or
        [string]::Equals(
            $TestPackageName,
            $script:NormalDebugTestApplicationId,
            [StringComparison]::Ordinal)) {
        $reasons.Add("PRODUCTION_INSTRUMENTATION")
    } elseif (-not [string]::Equals(
            $TestPackageName,
            $script:HarnessTestApplicationId,
            [StringComparison]::Ordinal)) {
        $reasons.Add("TEST_PACKAGE")
    }

    if ([string]::IsNullOrWhiteSpace($AppVariantName)) {
        $reasons.Add("MISSING_APP_VARIANT")
    } elseif (-not [string]::Equals(
            $AppVariantName,
            $script:HarnessVariantName,
            [StringComparison]::Ordinal)) {
        $reasons.Add("APP_VARIANT")
    }
    if ([string]::IsNullOrWhiteSpace($TestVariantName)) {
        $reasons.Add("MISSING_TEST_VARIANT")
    } elseif (-not [string]::Equals(
            $TestVariantName,
            $script:HarnessTestVariantName,
            [StringComparison]::Ordinal)) {
        $reasons.Add("TEST_VARIANT")
    }

    if ([string]::IsNullOrWhiteSpace($TestTargetPackage)) {
        $reasons.Add("MISSING_TARGET_PACKAGE")
    } elseif ([string]::Equals(
            $TestTargetPackage,
            $script:NormalDebugApplicationId,
            [StringComparison]::Ordinal)) {
        $reasons.Add("INSTRUMENTATION_TARGETS_PRODUCTION")
    } elseif (-not [string]::Equals(
            $TestTargetPackage,
            $script:HarnessApplicationId,
            [StringComparison]::Ordinal)) {
        $reasons.Add("TARGET_PACKAGE")
    }

    if ([string]::IsNullOrWhiteSpace($InstrumentationRunner)) {
        $reasons.Add("MISSING_RUNNER")
    } elseif (-not [string]::Equals(
            $InstrumentationRunner,
            $script:HarnessInstrumentationRunner,
            [StringComparison]::Ordinal)) {
        $reasons.Add("RUNNER")
    }

    if ([string]::IsNullOrWhiteSpace($AppCertificateSha256) -or
        $AppCertificateSha256 -notmatch "^[0-9A-Fa-f]{64}$") {
        $reasons.Add("INVALID_APP_CERTIFICATE")
    }
    if ([string]::IsNullOrWhiteSpace($TestCertificateSha256) -or
        $TestCertificateSha256 -notmatch "^[0-9A-Fa-f]{64}$") {
        $reasons.Add("INVALID_TEST_CERTIFICATE")
    }
    if ([string]::IsNullOrWhiteSpace($ExpectedCertificateSha256) -or
        $ExpectedCertificateSha256 -notmatch "^[0-9A-Fa-f]{64}$") {
        $reasons.Add("INVALID_EXPECTED_CERTIFICATE")
    }
    if ($AppCertificateSha256 -match "^[0-9A-Fa-f]{64}$" -and
        -not [string]::Equals(
            $AppCertificateSha256,
            $ExpectedCertificateSha256,
            [StringComparison]::OrdinalIgnoreCase)) {
        $reasons.Add("UNEXPECTED_APP_CERTIFICATE")
    }
    if ($TestCertificateSha256 -match "^[0-9A-Fa-f]{64}$" -and
        -not [string]::Equals(
            $TestCertificateSha256,
            $ExpectedCertificateSha256,
            [StringComparison]::OrdinalIgnoreCase)) {
        $reasons.Add("UNEXPECTED_TEST_CERTIFICATE")
    }
    if ($AppCertificateSha256 -match "^[0-9A-Fa-f]{64}$" -and
        $TestCertificateSha256 -match "^[0-9A-Fa-f]{64}$" -and
        -not [string]::Equals(
            $AppCertificateSha256,
            $TestCertificateSha256,
            [StringComparison]::OrdinalIgnoreCase)) {
        $reasons.Add("CERTIFICATE_PAIR_MISMATCH")
    }
    if (-not [string]::IsNullOrWhiteSpace($AppPackageName) -and
        [string]::Equals(
            $AppPackageName,
            $TestPackageName,
            [StringComparison]::Ordinal)) {
        $reasons.Add("PACKAGE_PAIR_COLLISION")
    }

    return [pscustomobject]@{
        Accepted = ($reasons.Count -eq 0)
        Reasons = [string[]]$reasons.ToArray()
        AppPackageName = $AppPackageName
        TestPackageName = $TestPackageName
        TestTargetPackage = $TestTargetPackage
        InstrumentationRunner = $InstrumentationRunner
        AppCertificateSha256 = $AppCertificateSha256
        TestCertificateSha256 = $TestCertificateSha256
        ExpectedCertificateSha256 = $ExpectedCertificateSha256
    }
}

function Test-HarnessArtifactFreshness {
    param(
        [AllowNull()]
        $AppLastWriteUtc,
        [AllowNull()]
        $TestLastWriteUtc,
        [Parameter(Mandatory = $true)]
        [datetime]$NowUtc,
        [int]$MaximumAgeHours = $script:MaximumArtifactAgeHours,
        [int]$MaximumPairSkewMinutes = $script:MaximumPairSkewMinutes
    )

    $reasons = New-Object System.Collections.Generic.List[string]
    $appTimestamp = $null
    $testTimestamp = $null
    if ($null -eq $AppLastWriteUtc) {
        $reasons.Add("MISSING_APP_TIMESTAMP")
    } else {
        try {
            $appTimestamp = ([datetime]$AppLastWriteUtc).ToUniversalTime()
        } catch {
            $reasons.Add("INVALID_APP_TIMESTAMP")
        }
    }
    if ($null -eq $TestLastWriteUtc) {
        $reasons.Add("MISSING_TEST_TIMESTAMP")
    } else {
        try {
            $testTimestamp = ([datetime]$TestLastWriteUtc).ToUniversalTime()
        } catch {
            $reasons.Add("INVALID_TEST_TIMESTAMP")
        }
    }

    $appAgeHours = $null
    $testAgeHours = $null
    $pairSkewMinutes = $null
    $now = $NowUtc.ToUniversalTime()
    if ($null -ne $appTimestamp) {
        $appAgeHours = ($now - $appTimestamp).TotalHours
        if ($appTimestamp -gt $now.AddMinutes(5)) {
            $reasons.Add("FUTURE_APP_TIMESTAMP")
        } elseif ($appAgeHours -gt $MaximumAgeHours) {
            $reasons.Add("STALE_APP_ARTIFACT")
        }
    }
    if ($null -ne $testTimestamp) {
        $testAgeHours = ($now - $testTimestamp).TotalHours
        if ($testTimestamp -gt $now.AddMinutes(5)) {
            $reasons.Add("FUTURE_TEST_TIMESTAMP")
        } elseif ($testAgeHours -gt $MaximumAgeHours) {
            $reasons.Add("STALE_TEST_ARTIFACT")
        }
    }
    if ($null -ne $appTimestamp -and $null -ne $testTimestamp) {
        $pairSkewMinutes = [math]::Abs(
            ($appTimestamp - $testTimestamp).TotalMinutes
        )
        if ($pairSkewMinutes -gt $MaximumPairSkewMinutes) {
            $reasons.Add("PAIR_SKEW")
        }
    }

    return [pscustomobject]@{
        Accepted = ($reasons.Count -eq 0)
        Reasons = [string[]]$reasons.ToArray()
        AppAgeHours = $appAgeHours
        TestAgeHours = $testAgeHours
        PairSkewMinutes = $pairSkewMinutes
        MaximumAgeHours = $MaximumAgeHours
        MaximumPairSkewMinutes = $MaximumPairSkewMinutes
    }
}

function Test-HarnessInstrumentationManifest {
    param(
        [AllowNull()]
        [string]$InstrumentationPackage,
        [AllowNull()]
        [string]$TargetPackage,
        [AllowNull()]
        [string]$RunnerClass,
        [AllowNull()]
        [string]$TestClass
    )

    $reasons = New-Object System.Collections.Generic.List[string]
    if ([string]::IsNullOrWhiteSpace($InstrumentationPackage)) {
        $reasons.Add("MISSING_INSTRUMENTATION_PACKAGE")
    } elseif (-not [string]::Equals(
            $InstrumentationPackage,
            $script:HarnessTestApplicationId,
            [StringComparison]::Ordinal)) {
        $reasons.Add("INSTRUMENTATION_PACKAGE")
    }
    if ([string]::IsNullOrWhiteSpace($TargetPackage)) {
        $reasons.Add("MISSING_TARGET_PACKAGE")
    } elseif ([string]::Equals(
            $TargetPackage,
            $script:NormalDebugApplicationId,
            [StringComparison]::Ordinal)) {
        $reasons.Add("TARGETS_PRODUCTION")
    } elseif (-not [string]::Equals(
            $TargetPackage,
            $script:HarnessApplicationId,
            [StringComparison]::Ordinal)) {
        $reasons.Add("TARGET_PACKAGE")
    }
    if ([string]::IsNullOrWhiteSpace($RunnerClass)) {
        $reasons.Add("MISSING_RUNNER")
    } elseif (-not [string]::Equals(
            $RunnerClass,
            $script:HarnessInstrumentationRunner,
            [StringComparison]::Ordinal)) {
        $reasons.Add("RUNNER")
    }
    if (-not [string]::IsNullOrWhiteSpace($TestClass) -and
        -not [string]::Equals(
            $TestClass,
            $script:HarnessInstrumentationClass,
            [StringComparison]::Ordinal)) {
        $reasons.Add("TEST_CLASS")
    }

    return [pscustomobject]@{
        Accepted = ($reasons.Count -eq 0)
        Reasons = [string[]]$reasons.ToArray()
        InstrumentationPackage = $InstrumentationPackage
        TargetPackage = $TargetPackage
        RunnerClass = $RunnerClass
        TestClass = $TestClass
    }
}

function Read-HarnessInstrumentationManifestText {
    param(
        [AllowNull()]
        [string]$Text
    )

    if ([string]::IsNullOrWhiteSpace($Text)) {
        return [pscustomobject]@{
            Found = $false
            Name = $null
            TargetPackage = $null
        }
    }
    $block = [regex]::Match(
        $Text,
        "(?ms)^[ \t]*E: instrumentation\b(?<body>.*?)(?=^[ \t]*E: |\z)"
    )
    if (-not $block.Success) {
        return [pscustomobject]@{
            Found = $false
            Name = $null
            TargetPackage = $null
        }
    }
    $nameMatch = [regex]::Match(
        $block.Groups["body"].Value,
        '(?im)A:\s+[^\r\n"]*:name(?:\([^)]*\))?="([^"]+)"'
    )
    $targetMatch = [regex]::Match(
        $block.Groups["body"].Value,
        '(?im)A:\s+[^\r\n"]*:targetPackage(?:\([^)]*\))?="([^"]+)"'
    )
    return [pscustomobject]@{
        Found = $true
        Name = if ($nameMatch.Success) { $nameMatch.Groups[1].Value } else { $null }
        TargetPackage = if ($targetMatch.Success) {
            $targetMatch.Groups[1].Value
        } else {
            $null
        }
    }
}

function Get-HarnessMergedManifestDirectory {
    param(
        [Parameter(Mandatory = $true)]
        [string]$RepositoryRoot,
        [Parameter(Mandatory = $true)]
        [ValidateSet("Harness", "HarnessTest", "Debug")]
        [string]$Kind
    )

    $relative = switch ($Kind) {
        "Harness" {
            "android\app\build\intermediates\merged_manifests\syncRuntimeHarness"
        }
        "HarnessTest" {
            "android\app\build\intermediates\merged_manifest\syncRuntimeHarnessAndroidTest"
        }
        "Debug" {
            "android\app\build\intermediates\merged_manifests\debug"
        }
    }
    return Get-PreflightFullPath -Path (Join-Path $RepositoryRoot $relative)
}

function Read-HarnessMergedManifestText {
    param(
        [Parameter(Mandatory = $true)]
        [string]$RepositoryRoot,
        [Parameter(Mandatory = $true)]
        [ValidateSet("Harness", "HarnessTest", "Debug")]
        [string]$Kind
    )

    $directory = Get-HarnessMergedManifestDirectory -RepositoryRoot $RepositoryRoot `
        -Kind $Kind
    if (-not (Test-Path -LiteralPath $directory -PathType Container)) {
        throw "The generated $Kind merged manifest directory is missing."
    }
    $files = @(
        Get-ChildItem -LiteralPath $directory -Recurse -Filter "AndroidManifest.xml" -File
    )
    if ($files.Count -eq 0) {
        throw "The generated $Kind merged manifest is missing."
    }
    if ($files.Count -gt 1) {
        throw "The generated $Kind merged manifest is ambiguous: $($files.Count) files found."
    }
    if ($files[0].Length -le 0) {
        throw "The generated $Kind merged manifest is empty."
    }
    return Get-Content -LiteralPath $files[0].FullName -Raw
}

function Test-HarnessMergedManifestText {
    param(
        [AllowNull()]
        [string]$Text
    )

    $reasons = New-Object System.Collections.Generic.List[string]
    if ([string]::IsNullOrWhiteSpace($Text)) {
        $reasons.Add("EMPTY_MANIFEST")
    } else {
        if ($Text -notmatch 'package="id\.mfahmifauzy\.tuntas\.syncruntimeharness"') {
            $reasons.Add("HARNESS_PACKAGE")
        }
        if ($Text -notmatch
            'android:name="id\.mfahmifauzy\.tuntas\.harness\.SyncRuntimeHarnessApplication"') {
            $reasons.Add("HARNESS_APPLICATION_CLASS")
        }
        if ($Text -match 'android:name="androidx\.work\.WorkManagerInitializer"') {
            $reasons.Add("WORK_MANAGER_INITIALIZER_PRESENT")
        }
        if ($Text -notmatch 'androidx\.emoji2\.text\.EmojiCompatInitializer') {
            $reasons.Add("EMOJI_INITIALIZER_MISSING")
        }
        if ($Text -notmatch 'androidx\.lifecycle\.ProcessLifecycleInitializer') {
            $reasons.Add("PROCESS_LIFECYCLE_INITIALIZER_MISSING")
        }
        if ($Text -notmatch 'androidx\.profileinstaller\.ProfileInstallerInitializer') {
            $reasons.Add("PROFILE_INSTALLER_INITIALIZER_MISSING")
        }
        if ($Text -match 'android:name="id\.mfahmifauzy\.tuntas\.TuntasApplication"') {
            $reasons.Add("PRODUCTION_APPLICATION_CLASS_PRESENT")
        }
        if ($Text -match 'android:name="id\.mfahmifauzy\.tuntas\.MainActivity"') {
            $reasons.Add("PRODUCTION_LAUNCHER_PRESENT")
        }
        if ($Text -match 'android\.intent\.category\.LAUNCHER') {
            $reasons.Add("LAUNCHER_CATEGORY_PRESENT")
        }
        if ($Text -match 'package="id\.mfahmifauzy\.tuntas"') {
            $reasons.Add("PRODUCTION_PACKAGE_PRESENT")
        }
    }

    return [pscustomobject]@{
        Accepted = ($reasons.Count -eq 0)
        Reasons = [string[]]$reasons.ToArray()
    }
}

function Test-HarnessTestMergedManifestText {
    param(
        [AllowNull()]
        [string]$Text
    )

    $reasons = New-Object System.Collections.Generic.List[string]
    if ([string]::IsNullOrWhiteSpace($Text)) {
        $reasons.Add("EMPTY_MANIFEST")
    } else {
        if ($Text -notmatch
            'package="id\.mfahmifauzy\.tuntas\.syncruntimeharness\.test"') {
            $reasons.Add("INSTRUMENTATION_PACKAGE")
        }
        if ($Text -notmatch
            'android:targetPackage="id\.mfahmifauzy\.tuntas\.syncruntimeharness"') {
            $reasons.Add("TARGET_PACKAGE")
        }
        if ($Text -match 'android:targetPackage="id\.mfahmifauzy\.tuntas"') {
            $reasons.Add("TARGETS_PRODUCTION")
        }
        if ($Text -notmatch 'androidx\.test\.runner\.AndroidJUnitRunner') {
            $reasons.Add("RUNNER")
        }
    }

    return [pscustomobject]@{
        Accepted = ($reasons.Count -eq 0)
        Reasons = [string[]]$reasons.ToArray()
    }
}

function Test-ProductionMergedManifestText {
    param(
        [AllowNull()]
        [string]$Text
    )

    $reasons = New-Object System.Collections.Generic.List[string]
    if ([string]::IsNullOrWhiteSpace($Text)) {
        $reasons.Add("EMPTY_MANIFEST")
    } else {
        if ($Text -notmatch 'package="id\.mfahmifauzy\.tuntas"') {
            $reasons.Add("PRODUCTION_PACKAGE")
        }
        if ($Text -notmatch
            'android:name="id\.mfahmifauzy\.tuntas\.TuntasApplication"') {
            $reasons.Add("PRODUCTION_APPLICATION_CLASS")
        }
        if ($Text -notmatch
            'android:name="androidx\.work\.WorkManagerInitializer"') {
            $reasons.Add("WORK_MANAGER_INITIALIZER_MISSING")
        }
        if ($Text -notmatch 'android:name="id\.mfahmifauzy\.tuntas\.MainActivity"') {
            $reasons.Add("PRODUCTION_LAUNCHER_MISSING")
        }
        if ($Text -notmatch 'android\.intent\.category\.LAUNCHER') {
            $reasons.Add("LAUNCHER_CATEGORY_MISSING")
        }
        if ($Text -match 'id\.mfahmifauzy\.tuntas\.syncruntimeharness') {
            $reasons.Add("HARNESS_IDENTITY_PRESENT")
        }
        if ($Text -match
            'android:name="id\.mfahmifauzy\.tuntas\.harness\.SyncRuntimeHarnessApplication"') {
            $reasons.Add("HARNESS_APPLICATION_PRESENT")
        }
    }

    return [pscustomobject]@{
        Accepted = ($reasons.Count -eq 0)
        Reasons = [string[]]$reasons.ToArray()
    }
}

function Test-ProductionSourceManifest {
    param(
        [AllowNull()]
        [string]$Text,
        [AllowNull()]
        [string]$Sha256
    )

    $reasons = New-Object System.Collections.Generic.List[string]
    if ([string]::IsNullOrWhiteSpace($Sha256) -or
        -not [string]::Equals(
            $Sha256,
            $script:ExpectedProductionManifestSha256,
            [StringComparison]::OrdinalIgnoreCase)) {
        $reasons.Add("PRODUCTION_MANIFEST_HASH")
    }
    if ([string]::IsNullOrWhiteSpace($Text)) {
        $reasons.Add("EMPTY_PRODUCTION_MANIFEST")
    } else {
        if ($Text -notmatch 'android:name="\.TuntasApplication"') {
            $reasons.Add("PRODUCTION_APPLICATION_CLASS")
        }
        if ($Text -notmatch 'android\.intent\.category\.LAUNCHER') {
            $reasons.Add("PRODUCTION_LAUNCHER_MISSING")
        }
        if ($Text -match 'syncruntimeharness') {
            $reasons.Add("HARNESS_IDENTITY_PRESENT")
        }
    }

    return [pscustomobject]@{
        Accepted = ($reasons.Count -eq 0)
        Reasons = [string[]]$reasons.ToArray()
        ExpectedSha256 = $script:ExpectedProductionManifestSha256
    }
}

function Test-HarnessBuildConfiguration {
    param(
        [AllowNull()]
        [string]$Text
    )

    $reasons = New-Object System.Collections.Generic.List[string]
    if ([string]::IsNullOrWhiteSpace($Text)) {
        $reasons.Add("EMPTY_BUILD_CONFIGURATION")
    } else {
        if ($Text -notmatch 'create\("syncRuntimeHarness"\)') {
            $reasons.Add("HARNESS_VARIANT_MISSING")
        }
        if ($Text -notmatch 'applicationIdSuffix\s*=\s*"\.syncruntimeharness"') {
            $reasons.Add("HARNESS_APPLICATION_ID_SUFFIX_MISSING")
        }
        if ($Text -notmatch 'providers\.gradleProperty\("syncRuntimeHarnessTestBuild"\)') {
            $reasons.Add("HARNESS_TEST_PROPERTY_MISSING")
        }
        if ($Text -notmatch [regex]::Escape($script:HarnessInstrumentationClass)) {
            $reasons.Add("HARNESS_TEST_CLASS_MISSING")
        }
        $conditionalIndex = $Text.IndexOf('if (syncRuntimeHarnessTestBuild)')
        $testBuildTypeIndex = $Text.IndexOf('testBuildType = "syncRuntimeHarness"')
        if ($conditionalIndex -lt 0 -or
            $testBuildTypeIndex -lt 0 -or
            $testBuildTypeIndex -lt $conditionalIndex) {
            $reasons.Add("HARNESS_TEST_BUILD_NOT_GATED")
        }
        if ($Text -notmatch 'signingConfig\s*=\s*signingConfigs\.getByName\("debug"\)') {
            $reasons.Add("HARNESS_SIGNING_CONFIG_MISSING")
        }
    }

    return [pscustomobject]@{
        Accepted = ($reasons.Count -eq 0)
        Reasons = [string[]]$reasons.ToArray()
    }
}

function Get-HarnessStagePlan {
    param(
        [Parameter(Mandatory = $true)]
        [ValidateSet("Preflight", "Instrumentation")]
        [string]$Stage,
        [switch]$OwnerApproved
    )

    if (-not $OwnerApproved) {
        return [pscustomobject]@{
            Accepted = $false
            Stage = $Stage
            Approved = $false
            Reason = "OWNER_APPROVAL_REQUIRED"
            Commands = @()
            InstallsApks = $false
            LaunchesInstrumentation = $false
            ExpectedTestClass = $script:HarnessInstrumentationClass
        }
    }

    $commands = New-Object System.Collections.Generic.List[object]
    $commands.Add([pscustomobject]@{
        Name = "inventory"
        TargetDevice = $false
        Arguments = @("devices", "-l")
        TimeoutSeconds = 30
        LaunchesInstrumentation = $false
    })
    foreach ($property in @(
            "ro.product.manufacturer",
            "ro.product.model",
            "ro.build.version.release",
            "ro.build.version.sdk",
            "sys.boot_completed")) {
        $safeName = $property -replace "[^A-Za-z0-9]+", "-"
        $commands.Add([pscustomobject]@{
            Name = "property-$safeName"
            TargetDevice = $true
            Arguments = @("shell", "getprop", $property)
            TimeoutSeconds = 30
            LaunchesInstrumentation = $false
        })
    }

    if ($Stage -eq "Instrumentation") {
        $commands.Add([pscustomobject]@{
            Name = "install-harness-application"
            TargetDevice = $true
            Arguments = @(
                "install", "-r",
                "{HARNESS_APPLICATION_APK}"
            )
            TimeoutSeconds = 300
            LaunchesInstrumentation = $false
        })
        $commands.Add([pscustomobject]@{
            Name = "install-harness-instrumentation"
            TargetDevice = $true
            Arguments = @(
                "install", "-r",
                "{HARNESS_INSTRUMENTATION_APK}"
            )
            TimeoutSeconds = 300
            LaunchesInstrumentation = $false
        })
        $commands.Add([pscustomobject]@{
            Name = "instrument-harness-preflight"
            TargetDevice = $true
            Arguments = @(
                "shell", "am", "instrument", "-w",
                "-e", "class", $script:HarnessInstrumentationClass,
                "$script:HarnessTestApplicationId/$script:HarnessInstrumentationRunner"
            )
            TimeoutSeconds = 900
            LaunchesInstrumentation = $true
        })
    }

    return [pscustomobject]@{
        Accepted = $true
        Stage = $Stage
        Approved = $true
        Reason = "ACCEPTED"
        Commands = [object[]]$commands.ToArray()
        InstallsApks = ($Stage -eq "Instrumentation")
        LaunchesInstrumentation = ($Stage -eq "Instrumentation")
        ExpectedTestClass = $script:HarnessInstrumentationClass
    }
}

function Get-HarnessApkIdentity {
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

    if (-not (Test-Path -LiteralPath $ApkPath -PathType Leaf)) {
        throw "The $Name APK is missing."
    }
    $badging = Invoke-PreflightProcessCapture -Name "$Name-badging" `
        -FilePath $AaptPath -Arguments @("dump", "badging", $ApkPath)
    if ($badging.TimedOut -or $badging.ExitCode -ne 0 -or
        $badging.Stdout -notmatch "(?m)^package: name='([^']+)'") {
        throw "Could not inspect the package name in the $Name APK."
    }
    $packageName = $Matches[1]

    $signature = Invoke-PreflightProcessCapture -Name "$Name-signature" `
        -FilePath $ApksignerPath `
        -Arguments @("verify", "--verbose", "--print-certs", $ApkPath)
    if ($signature.TimedOut -or $signature.ExitCode -ne 0 -or
        $signature.Stdout -notmatch "(?im)certificate SHA-256 digest:\s*([0-9a-f:]+)") {
        throw "Could not verify the APK signature for $Name."
    }
    $certificateDigest = ($Matches[1] -replace ":", "").ToLowerInvariant()

    $file = Get-Item -LiteralPath $ApkPath
    return [pscustomobject]@{
        name = $Name
        path = $file.FullName
        fileName = $file.Name
        length = [long]$file.Length
        lastWriteUtc = $file.LastWriteTimeUtc
        packageName = $packageName
        sha256 = (Get-FileHash -LiteralPath $ApkPath -Algorithm SHA256).Hash
        certificateSha256 = $certificateDigest
    }
}

function Get-HarnessApkInstrumentationManifest {
    param(
        [Parameter(Mandatory = $true)]
        [string]$ApkPath,
        [Parameter(Mandatory = $true)]
        [string]$AaptPath
    )

    $result = Invoke-PreflightProcessCapture -Name "instrumentation-manifest" `
        -FilePath $AaptPath `
        -Arguments @("dump", "xmltree", $ApkPath, "AndroidManifest.xml")
    if ($result.TimedOut -or $result.ExitCode -ne 0) {
        throw "Could not inspect the instrumentation APK manifest."
    }
    return Read-HarnessInstrumentationManifestText -Text $result.Stdout
}

function New-HarnessHostResourceAssessment {
    param(
        [long]$TotalPhysicalBytes,
        [long]$AvailablePhysicalBytes,
        [long]$CommittedBytes,
        [long]$CommitLimitBytes,
        [object[]]$Disks = @()
    )

    $measured = ($TotalPhysicalBytes -gt 0 -and
        $AvailablePhysicalBytes -ge 0 -and
        $CommittedBytes -ge 0 -and
        $CommitLimitBytes -ge 0)
    $readiness = if ($measured) { "UNVERIFIED" } else { "UNMEASURED" }
    return [pscustomobject]@{
        hostUtc = [DateTime]::UtcNow.ToString("o")
        totalPhysicalBytes = $TotalPhysicalBytes
        availablePhysicalBytes = $AvailablePhysicalBytes
        committedBytes = $CommittedBytes
        commitLimitBytes = $CommitLimitBytes
        disks = @($Disks)
        readiness = $readiness
        thresholdEstablished = $false
        thresholdDescription =
            "No project-specific physical USB host resource threshold is approved."
        memoryRecommendation = "NONE"
    }
}

function Get-HarnessHostSnapshot {
    $computer = Get-CimInstance -ClassName Win32_ComputerSystem
    $memory = Get-CimInstance -ClassName Win32_PerfFormattedData_PerfOS_Memory
    if ($null -eq $computer -or $null -eq $memory) {
        return New-HarnessHostResourceAssessment -TotalPhysicalBytes 0 `
            -AvailablePhysicalBytes 0 -CommittedBytes 0 -CommitLimitBytes 0
    }
    $disks = @(Get-CimInstance -ClassName Win32_LogicalDisk -Filter "DriveType = 3" |
        ForEach-Object {
            [pscustomobject]@{
                volume = $_.DeviceID
                sizeBytes = [long]$_.Size
                freeBytes = [long]$_.FreeSpace
            }
        })
    return New-HarnessHostResourceAssessment `
        -TotalPhysicalBytes ([long]$computer.TotalPhysicalMemory) `
        -AvailablePhysicalBytes ([long]$memory.AvailableBytes) `
        -CommittedBytes ([long]$memory.CommittedBytes) `
        -CommitLimitBytes ([long]$memory.CommitLimit) `
        -Disks $disks
}
