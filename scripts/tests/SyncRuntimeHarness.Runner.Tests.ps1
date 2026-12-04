# TUNTAS sync runtime harness runner static tests.
#
# These tests use only synthetic data and local files. They never invoke ADB,
# enumerate devices, install APKs, run instrumentation, start Gradle, or touch
# an emulator or physical device.

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$helperPath = Join-Path $PSScriptRoot "..\SyncRuntimeHarnessPreflight.Common.ps1"
. (Resolve-Path -LiteralPath $helperPath).Path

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

function Test-ReasonsContain {
    param(
        [AllowNull()]
        $Reasons,
        [Parameter(Mandatory = $true)]
        [string]$Expected
    )
    return @($Reasons) -contains $Expected
}

function Get-FlattenedArguments {
    param(
        [AllowNull()]
        $Commands
    )
    return (@($Commands) | ForEach-Object { @($_.Arguments) }) -join " "
}

$repositoryRoot = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot "..\..")).Path
$sandbox = Join-Path $env:TEMP ("tuntas-harness-runner-tests-" +
    [Guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $sandbox -ErrorAction Stop | Out-Null

try {
    $contract = Get-HarnessContract
    $expectedCertificate = $contract.ExpectedSigningCertificateSha256

    # A. Contract constants.
    Assert-Equal $contract.ApplicationId "id.mfahmifauzy.tuntas.syncruntimeharness" `
        "A1 harness application ID is exact"
    Assert-Equal $contract.TestApplicationId `
        "id.mfahmifauzy.tuntas.syncruntimeharness.test" `
        "A2 harness instrumentation package is exact"
    Assert-Equal $contract.ApplicationClass `
        "id.mfahmifauzy.tuntas.harness.SyncRuntimeHarnessApplication" `
        "A3 harness application class is exact"
    Assert-Equal $contract.InstrumentationRunner `
        "androidx.test.runner.AndroidJUnitRunner" `
        "A4 harness instrumentation runner is exact"
    Assert-Equal $contract.InstrumentationClass `
        "id.mfahmifauzy.tuntas.data.sync.SyncRuntimeHarnessIsolationPreflightInstrumentedTest" `
        "A5 harness instrumentation class is exact"
    Assert-Equal $contract.VariantName "syncRuntimeHarness" `
        "A6 harness variant is exact"
    Assert-Equal $contract.TestVariantName "syncRuntimeHarnessAndroidTest" `
        "A7 harness test variant is exact"
    Assert-Equal $contract.AppApkFileName "app-syncRuntimeHarness.apk" `
        "A8 harness APK file name is exact"
    Assert-Equal $contract.TestApkFileName "app-syncRuntimeHarness-androidTest.apk" `
        "A9 harness test APK file name is exact"
    Assert-Equal $contract.NormalDebugApplicationId "id.mfahmifauzy.tuntas" `
        "A10 normal debug application ID is recorded for rejection"
    Assert-True ($contract.NormalDebugApplicationId -ne $contract.ApplicationId) `
        "A11 harness application ID is distinct from normal debug"
    Assert-True ($expectedCertificate -match "^[0-9a-f]{64}$") `
        "A12 debug signing certificate fingerprint is pinned"
    Assert-Equal $contract.EvidenceRootRelativePath `
        "docs\reports\evidence\phase_02d_5a_8" `
        "A13 evidence root remains the approved phase directory"

    # B. Output metadata identity.
    $validAppMetadata = Test-HarnessMetadataIdentity -Kind "Application" `
        -MetadataApplicationId $contract.ApplicationId `
        -MetadataVariantName $contract.VariantName `
        -MetadataOutputFile $contract.AppApkFileName `
        -ActualFileName $contract.AppApkFileName
    Assert-True $validAppMetadata.Accepted "B1 valid harness application metadata is accepted"
    $validTestMetadata = Test-HarnessMetadataIdentity -Kind "Instrumentation" `
        -MetadataApplicationId $contract.TestApplicationId `
        -MetadataVariantName $contract.TestVariantName `
        -MetadataOutputFile $contract.TestApkFileName `
        -ActualFileName $contract.TestApkFileName
    Assert-True $validTestMetadata.Accepted "B2 valid harness test metadata is accepted"
    $debugMetadata = Test-HarnessMetadataIdentity -Kind "Application" `
        -MetadataApplicationId $contract.NormalDebugApplicationId `
        -MetadataVariantName "debug" `
        -MetadataOutputFile "app-debug.apk" `
        -ActualFileName "app-debug.apk"
    Assert-True (-not $debugMetadata.Accepted -and
        (Test-ReasonsContain $debugMetadata.Reasons "NORMAL_DEBUG_IDENTITY")) `
        "B3 normal debug metadata is rejected as harness metadata"
    $debugTestMetadata = Test-HarnessMetadataIdentity -Kind "Instrumentation" `
        -MetadataApplicationId $contract.NormalDebugTestApplicationId `
        -MetadataVariantName "debug" `
        -MetadataOutputFile "app-debug-androidTest.apk" `
        -ActualFileName "app-debug-androidTest.apk"
    Assert-True (-not $debugTestMetadata.Accepted -and
        (Test-ReasonsContain $debugTestMetadata.Reasons "NORMAL_DEBUG_IDENTITY")) `
        "B4 normal debug instrumentation metadata is rejected"
    $wrongVariantMetadata = Test-HarnessMetadataIdentity -Kind "Application" `
        -MetadataApplicationId $contract.ApplicationId `
        -MetadataVariantName "debug" `
        -MetadataOutputFile $contract.AppApkFileName `
        -ActualFileName $contract.AppApkFileName
    Assert-True (-not $wrongVariantMetadata.Accepted -and
        (Test-ReasonsContain $wrongVariantMetadata.Reasons "METADATA_VARIANT")) `
        "B5 wrong build variant metadata is rejected"
    $wrongOutputMetadata = Test-HarnessMetadataIdentity -Kind "Instrumentation" `
        -MetadataApplicationId $contract.TestApplicationId `
        -MetadataVariantName $contract.TestVariantName `
        -MetadataOutputFile "app-debug.apk" `
        -ActualFileName "app-debug.apk"
    Assert-True (-not $wrongOutputMetadata.Accepted -and
        (Test-ReasonsContain $wrongOutputMetadata.Reasons "OUTPUT_FILE")) `
        "B6 wrong output file metadata is rejected"
    $missingMetadata = Test-HarnessMetadataIdentity -Kind "Application" `
        -MetadataApplicationId "" -MetadataVariantName "" `
        -MetadataOutputFile "" -ActualFileName ""
    Assert-True (-not $missingMetadata.Accepted -and
        (Test-ReasonsContain $missingMetadata.Reasons "MISSING_METADATA_APPLICATION_ID")) `
        "B7 missing metadata identity is rejected"

    $appMetadataPath = Join-Path $sandbox "app-output-metadata.json"
    $appMetadataJson = [ordered]@{
        version = 3
        artifactType = [ordered]@{ type = "APK"; kind = "Directory" }
        applicationId = $contract.ApplicationId
        variantName = $contract.VariantName
        elements = @(
            [ordered]@{
                type = "SINGLE"
                outputFile = $contract.AppApkFileName
            }
        )
    }
    $appMetadataJson | ConvertTo-Json -Depth 5 |
        Set-Content -LiteralPath $appMetadataPath -Encoding UTF8
    $readMetadata = Read-HarnessOutputMetadata -Path $appMetadataPath
    Assert-Equal $readMetadata.ApplicationId $contract.ApplicationId `
        "B8 output metadata reader preserves the application ID"
    Assert-Equal $readMetadata.VariantName $contract.VariantName `
        "B9 output metadata reader preserves the variant"
    Assert-Equal $readMetadata.OutputFile $contract.AppApkFileName `
        "B10 output metadata reader preserves the output file"

    $zeroElementsPath = Join-Path $sandbox "zero-elements.json"
    ([ordered]@{
        version = 3
        artifactType = [ordered]@{ type = "APK"; kind = "Directory" }
        applicationId = $contract.ApplicationId
        variantName = $contract.VariantName
        elements = @()
    } | ConvertTo-Json -Depth 5) |
        Set-Content -LiteralPath $zeroElementsPath -Encoding UTF8
    Assert-Throws {
        Read-HarnessOutputMetadata -Path $zeroElementsPath
    } -Name "B11 metadata with zero outputs is rejected as ambiguous"

    $twoElementsPath = Join-Path $sandbox "two-elements.json"
    ([ordered]@{
        version = 3
        artifactType = [ordered]@{ type = "APK"; kind = "Directory" }
        applicationId = $contract.ApplicationId
        variantName = $contract.VariantName
        elements = @(
            [ordered]@{ outputFile = "one.apk" },
            [ordered]@{ outputFile = "two.apk" }
        )
    } | ConvertTo-Json -Depth 5) |
        Set-Content -LiteralPath $twoElementsPath -Encoding UTF8
    Assert-Throws {
        Read-HarnessOutputMetadata -Path $twoElementsPath
    } -Name "B12 metadata with multiple outputs is rejected as ambiguous"
    Assert-Throws {
        Read-HarnessOutputMetadata -Path (Join-Path $sandbox "missing.json")
    } -Name "B13 missing metadata file is rejected"
    $traversalMetadataPath = Join-Path $sandbox "traversal-output.json"
    ([ordered]@{
        version = 3
        artifactType = [ordered]@{ type = "APK"; kind = "Directory" }
        applicationId = $contract.ApplicationId
        variantName = $contract.VariantName
        elements = @([ordered]@{ outputFile = "..\outside.apk" })
    } | ConvertTo-Json -Depth 5) |
        Set-Content -LiteralPath $traversalMetadataPath -Encoding UTF8
    $traversalMetadata = Read-HarnessOutputMetadata -Path $traversalMetadataPath
    $traversalCheck = Test-HarnessMetadataIdentity -Kind "Application" `
        -MetadataApplicationId $traversalMetadata.ApplicationId `
        -MetadataVariantName $traversalMetadata.VariantName `
        -MetadataOutputFile $traversalMetadata.OutputFile
    Assert-True (-not $traversalCheck.Accepted -and
        (Test-ReasonsContain $traversalCheck.Reasons "OUTPUT_FILE_PATH")) `
        "B14 traversal output file name is rejected"

    # C. Artifact file and canonical path rules.
    $validAppFile = Test-HarnessArtifactFile -Kind "Application" `
        -Path (Join-Path $sandbox $contract.AppApkFileName) `
        -FileName $contract.AppApkFileName -Length 123 -Sha256 ("A" * 64)
    Assert-True $validAppFile.Accepted "C1 valid harness application APK file metadata is accepted"
    $validTestFile = Test-HarnessArtifactFile -Kind "Instrumentation" `
        -Path (Join-Path $sandbox $contract.TestApkFileName) `
        -FileName $contract.TestApkFileName -Length 456 -Sha256 ("B" * 64)
    Assert-True $validTestFile.Accepted "C2 valid harness test APK file metadata is accepted"
    $debugFile = Test-HarnessArtifactFile -Kind "Application" `
        -Path (Join-Path $sandbox "app-debug.apk") -FileName "app-debug.apk" `
        -Length 123 -Sha256 ("A" * 64)
    Assert-True (-not $debugFile.Accepted -and
        (Test-ReasonsContain $debugFile.Reasons "NORMAL_DEBUG_APK")) `
        "C3 normal debug APK is rejected as the harness APK"
    $emptyFile = Test-HarnessArtifactFile -Kind "Application" `
        -Path (Join-Path $sandbox $contract.AppApkFileName) `
        -FileName $contract.AppApkFileName -Length 0 -Sha256 ("A" * 64)
    Assert-True (-not $emptyFile.Accepted -and
        (Test-ReasonsContain $emptyFile.Reasons "EMPTY_ARTIFACT")) `
        "C4 empty artifact is rejected"
    $badHashFile = Test-HarnessArtifactFile -Kind "Application" `
        -Path (Join-Path $sandbox $contract.AppApkFileName) `
        -FileName $contract.AppApkFileName -Length 123 -Sha256 "not-a-hash"
    Assert-True (-not $badHashFile.Accepted -and
        (Test-ReasonsContain $badHashFile.Reasons "INVALID_SHA256")) `
        "C5 invalid SHA-256 is rejected"
    $nonApkFile = Test-HarnessArtifactFile -Kind "Application" `
        -Path (Join-Path $sandbox "artifact.zip") `
        -FileName $contract.AppApkFileName -Length 123 -Sha256 ("A" * 64)
    Assert-True (-not $nonApkFile.Accepted -and
        (Test-ReasonsContain $nonApkFile.Reasons "NOT_AN_APK")) `
        "C6 non-APK artifact is rejected"

    $canonicalApp = Test-HarnessCanonicalArtifactPath -RepositoryRoot $sandbox `
        -Kind "Application" -Path (
            Get-HarnessCanonicalArtifactPath -RepositoryRoot $sandbox `
                -Kind "Application"
        )
    Assert-True $canonicalApp.Accepted "C7 canonical harness application path is accepted"
    $nonCanonicalApp = Test-HarnessCanonicalArtifactPath -RepositoryRoot $sandbox `
        -Kind "Application" -Path (
            Join-Path $sandbox "android\app\build\outputs\apk\debug\app-debug.apk"
        )
    Assert-True (-not $nonCanonicalApp.Accepted -and
        (Test-ReasonsContain $nonCanonicalApp.Reasons "NON_CANONICAL_PATH")) `
        "C8 normal debug APK path is not a canonical harness path"
    $canonicalTest = Test-HarnessCanonicalArtifactPath -RepositoryRoot $sandbox `
        -Kind "Instrumentation" -Path (
            Get-HarnessCanonicalArtifactPath -RepositoryRoot $sandbox `
                -Kind "Instrumentation"
        )
    Assert-True $canonicalTest.Accepted "C9 canonical harness instrumentation path is accepted"

    # D. Application/instrumentation pair rules.
    $validPair = Test-HarnessArtifactPair `
        -AppPackageName $contract.ApplicationId `
        -TestPackageName $contract.TestApplicationId `
        -AppVariantName $contract.VariantName `
        -TestVariantName $contract.TestVariantName `
        -AppCertificateSha256 $expectedCertificate `
        -TestCertificateSha256 $expectedCertificate `
        -TestTargetPackage $contract.ApplicationId `
        -InstrumentationRunner $contract.InstrumentationRunner
    Assert-True $validPair.Accepted "D1 matching harness APK pair is accepted"
    $normalAppPair = Test-HarnessArtifactPair `
        -AppPackageName $contract.NormalDebugApplicationId `
        -TestPackageName $contract.TestApplicationId `
        -AppVariantName "debug" -TestVariantName $contract.TestVariantName `
        -AppCertificateSha256 $expectedCertificate `
        -TestCertificateSha256 $expectedCertificate `
        -TestTargetPackage $contract.ApplicationId `
        -InstrumentationRunner $contract.InstrumentationRunner
    Assert-True (-not $normalAppPair.Accepted -and
        (Test-ReasonsContain $normalAppPair.Reasons "NORMAL_DEBUG_APK")) `
        "D2 normal debug application package is rejected"
    $normalTestPair = Test-HarnessArtifactPair `
        -AppPackageName $contract.ApplicationId `
        -TestPackageName $contract.NormalDebugTestApplicationId `
        -AppVariantName $contract.VariantName `
        -TestVariantName $contract.TestVariantName `
        -AppCertificateSha256 $expectedCertificate `
        -TestCertificateSha256 $expectedCertificate `
        -TestTargetPackage $contract.ApplicationId `
        -InstrumentationRunner $contract.InstrumentationRunner
    Assert-True (-not $normalTestPair.Accepted -and
        (Test-ReasonsContain $normalTestPair.Reasons "PRODUCTION_INSTRUMENTATION")) `
        "D3 normal debug instrumentation package is rejected"
    $productionTargetPair = Test-HarnessArtifactPair `
        -AppPackageName $contract.ApplicationId `
        -TestPackageName $contract.TestApplicationId `
        -AppVariantName $contract.VariantName `
        -TestVariantName $contract.TestVariantName `
        -AppCertificateSha256 $expectedCertificate `
        -TestCertificateSha256 $expectedCertificate `
        -TestTargetPackage $contract.NormalDebugApplicationId `
        -InstrumentationRunner $contract.InstrumentationRunner
    Assert-True (-not $productionTargetPair.Accepted -and
        (Test-ReasonsContain $productionTargetPair.Reasons `
            "INSTRUMENTATION_TARGETS_PRODUCTION")) `
        "D4 instrumentation targeting the production application is rejected"
    $wrongTargetPair = Test-HarnessArtifactPair `
        -AppPackageName $contract.ApplicationId `
        -TestPackageName $contract.TestApplicationId `
        -AppVariantName $contract.VariantName `
        -TestVariantName $contract.TestVariantName `
        -AppCertificateSha256 $expectedCertificate `
        -TestCertificateSha256 $expectedCertificate `
        -TestTargetPackage "id.mfahmifauzy.tuntas.other" `
        -InstrumentationRunner $contract.InstrumentationRunner
    Assert-True (-not $wrongTargetPair.Accepted -and
        (Test-ReasonsContain $wrongTargetPair.Reasons "TARGET_PACKAGE")) `
        "D5 wrong instrumentation target package is rejected"
    $wrongRunnerPair = Test-HarnessArtifactPair `
        -AppPackageName $contract.ApplicationId `
        -TestPackageName $contract.TestApplicationId `
        -AppVariantName $contract.VariantName `
        -TestVariantName $contract.TestVariantName `
        -AppCertificateSha256 $expectedCertificate `
        -TestCertificateSha256 $expectedCertificate `
        -TestTargetPackage $contract.ApplicationId `
        -InstrumentationRunner "androidx.test.runner.AndroidJUnitRunnerOther"
    Assert-True (-not $wrongRunnerPair.Accepted -and
        (Test-ReasonsContain $wrongRunnerPair.Reasons "RUNNER")) `
        "D6 wrong instrumentation runner is rejected"
    $wrongCertificatePair = Test-HarnessArtifactPair `
        -AppPackageName $contract.ApplicationId `
        -TestPackageName $contract.TestApplicationId `
        -AppVariantName $contract.VariantName `
        -TestVariantName $contract.TestVariantName `
        -AppCertificateSha256 ("0" * 64) `
        -TestCertificateSha256 ("0" * 64) `
        -TestTargetPackage $contract.ApplicationId `
        -InstrumentationRunner $contract.InstrumentationRunner
    Assert-True (-not $wrongCertificatePair.Accepted -and
        (Test-ReasonsContain $wrongCertificatePair.Reasons `
            "UNEXPECTED_APP_CERTIFICATE")) `
        "D7 unexpected signing certificate is rejected"
    $mismatchedCertificatePair = Test-HarnessArtifactPair `
        -AppPackageName $contract.ApplicationId `
        -TestPackageName $contract.TestApplicationId `
        -AppVariantName $contract.VariantName `
        -TestVariantName $contract.TestVariantName `
        -AppCertificateSha256 $expectedCertificate `
        -TestCertificateSha256 ("0" * 64) `
        -TestTargetPackage $contract.ApplicationId `
        -InstrumentationRunner $contract.InstrumentationRunner
    Assert-True (-not $mismatchedCertificatePair.Accepted -and
        (Test-ReasonsContain $mismatchedCertificatePair.Reasons `
            "CERTIFICATE_PAIR_MISMATCH")) `
        "D8 mismatched application/instrumentation certificates are rejected"
    $wrongAppVariantPair = Test-HarnessArtifactPair `
        -AppPackageName $contract.ApplicationId `
        -TestPackageName $contract.TestApplicationId `
        -AppVariantName "debug" -TestVariantName $contract.TestVariantName `
        -AppCertificateSha256 $expectedCertificate `
        -TestCertificateSha256 $expectedCertificate `
        -TestTargetPackage $contract.ApplicationId `
        -InstrumentationRunner $contract.InstrumentationRunner
    Assert-True (-not $wrongAppVariantPair.Accepted -and
        (Test-ReasonsContain $wrongAppVariantPair.Reasons "APP_VARIANT")) `
        "D9 wrong application variant is rejected"
    $wrongTestVariantPair = Test-HarnessArtifactPair `
        -AppPackageName $contract.ApplicationId `
        -TestPackageName $contract.TestApplicationId `
        -AppVariantName $contract.VariantName `
        -TestVariantName "debug" `
        -AppCertificateSha256 $expectedCertificate `
        -TestCertificateSha256 $expectedCertificate `
        -TestTargetPackage $contract.ApplicationId `
        -InstrumentationRunner $contract.InstrumentationRunner
    Assert-True (-not $wrongTestVariantPair.Accepted -and
        (Test-ReasonsContain $wrongTestVariantPair.Reasons "TEST_VARIANT")) `
        "D10 wrong instrumentation variant is rejected"
    $collidingPair = Test-HarnessArtifactPair `
        -AppPackageName $contract.ApplicationId `
        -TestPackageName $contract.ApplicationId `
        -AppVariantName $contract.VariantName `
        -TestVariantName $contract.TestVariantName `
        -AppCertificateSha256 $expectedCertificate `
        -TestCertificateSha256 $expectedCertificate `
        -TestTargetPackage $contract.ApplicationId `
        -InstrumentationRunner $contract.InstrumentationRunner
    Assert-True (-not $collidingPair.Accepted -and
        (Test-ReasonsContain $collidingPair.Reasons "PACKAGE_PAIR_COLLISION")) `
        "D11 identical application and instrumentation packages are rejected"

    # E. Freshness and pair age.
    $now = [DateTime]::UtcNow
    $freshPair = Test-HarnessArtifactFreshness `
        -AppLastWriteUtc $now.AddHours(-2) `
        -TestLastWriteUtc $now.AddHours(-1.9) -NowUtc $now
    Assert-True $freshPair.Accepted "E1 fresh matching pair is accepted"
    $staleApp = Test-HarnessArtifactFreshness `
        -AppLastWriteUtc $now.AddHours(-25) `
        -TestLastWriteUtc $now.AddHours(-1) -NowUtc $now
    Assert-True (-not $staleApp.Accepted -and
        (Test-ReasonsContain $staleApp.Reasons "STALE_APP_ARTIFACT")) `
        "E2 stale application artifact is rejected"
    $staleTest = Test-HarnessArtifactFreshness `
        -AppLastWriteUtc $now.AddHours(-1) `
        -TestLastWriteUtc $now.AddHours(-25) -NowUtc $now
    Assert-True (-not $staleTest.Accepted -and
        (Test-ReasonsContain $staleTest.Reasons "STALE_TEST_ARTIFACT")) `
        "E3 stale instrumentation artifact is rejected"
    $skewedPair = Test-HarnessArtifactFreshness `
        -AppLastWriteUtc $now.AddHours(-4) `
        -TestLastWriteUtc $now.AddHours(-1) -NowUtc $now
    Assert-True (-not $skewedPair.Accepted -and
        (Test-ReasonsContain $skewedPair.Reasons "PAIR_SKEW")) `
        "E4 pair from different build times is rejected"
    $missingTimestamp = Test-HarnessArtifactFreshness `
        -AppLastWriteUtc $null -TestLastWriteUtc $null -NowUtc $now
    Assert-True (-not $missingTimestamp.Accepted -and
        (Test-ReasonsContain $missingTimestamp.Reasons "MISSING_APP_TIMESTAMP")) `
        "E5 missing artifact timestamp is rejected"
    $futureTimestamp = Test-HarnessArtifactFreshness `
        -AppLastWriteUtc $now.AddHours(1) `
        -TestLastWriteUtc $now.AddHours(1) -NowUtc $now
    Assert-True (-not $futureTimestamp.Accepted -and
        (Test-ReasonsContain $futureTimestamp.Reasons "FUTURE_APP_TIMESTAMP")) `
        "E6 future artifact timestamp is rejected"

    # F. Instrumentation manifest parsing and identity.
    $manifestText = @(
        "E: instrumentation (line=9)",
        '  A: http://schemas.android.com/apk/res/android:name(0x01010003)="androidx.test.runner.AndroidJUnitRunner" (Raw: "androidx.test.runner.AndroidJUnitRunner")',
        '  A: http://schemas.android.com/apk/res/android:targetPackage(0x01010003)="id.mfahmifauzy.tuntas.syncruntimeharness" (Raw: "id.mfahmifauzy.tuntas.syncruntimeharness")',
        "  E: application (line=16)"
    ) -join "`n"
    $parsedManifest = Read-HarnessInstrumentationManifestText -Text $manifestText
    Assert-True $parsedManifest.Found "F1 instrumentation manifest block is parsed"
    Assert-Equal $parsedManifest.Name $contract.InstrumentationRunner `
        "F2 parsed instrumentation runner is preserved"
    Assert-Equal $parsedManifest.TargetPackage $contract.ApplicationId `
        "F3 parsed instrumentation target is preserved"
    $validInstrumentation = Test-HarnessInstrumentationManifest `
        -InstrumentationPackage $contract.TestApplicationId `
        -TargetPackage $contract.ApplicationId `
        -RunnerClass $contract.InstrumentationRunner `
        -TestClass $contract.InstrumentationClass
    Assert-True $validInstrumentation.Accepted `
        "F4 matching instrumentation manifest and test class are accepted"
    $wrongManifestTarget = Test-HarnessInstrumentationManifest `
        -InstrumentationPackage $contract.TestApplicationId `
        -TargetPackage $contract.NormalDebugApplicationId `
        -RunnerClass $contract.InstrumentationRunner `
        -TestClass $contract.InstrumentationClass
    Assert-True (-not $wrongManifestTarget.Accepted -and
        (Test-ReasonsContain $wrongManifestTarget.Reasons "TARGETS_PRODUCTION")) `
        "F5 instrumentation targetPackage pointing to production is rejected"
    $unknownManifestTarget = Test-HarnessInstrumentationManifest `
        -InstrumentationPackage $contract.TestApplicationId `
        -TargetPackage "id.mfahmifauzy.tuntas.other" `
        -RunnerClass $contract.InstrumentationRunner `
        -TestClass $contract.InstrumentationClass
    Assert-True (-not $unknownManifestTarget.Accepted -and
        (Test-ReasonsContain $unknownManifestTarget.Reasons "TARGET_PACKAGE")) `
        "F6 unknown instrumentation targetPackage is rejected"
    $wrongManifestRunner = Test-HarnessInstrumentationManifest `
        -InstrumentationPackage $contract.TestApplicationId `
        -TargetPackage $contract.ApplicationId `
        -RunnerClass "androidx.test.runner.AndroidJUnitRunnerOther" `
        -TestClass $contract.InstrumentationClass
    Assert-True (-not $wrongManifestRunner.Accepted -and
        (Test-ReasonsContain $wrongManifestRunner.Reasons "RUNNER")) `
        "F7 wrong instrumentation runner class is rejected"
    $wrongInstrumentationPackage = Test-HarnessInstrumentationManifest `
        -InstrumentationPackage $contract.NormalDebugTestApplicationId `
        -TargetPackage $contract.ApplicationId `
        -RunnerClass $contract.InstrumentationRunner `
        -TestClass $contract.InstrumentationClass
    Assert-True (-not $wrongInstrumentationPackage.Accepted -and
        (Test-ReasonsContain $wrongInstrumentationPackage.Reasons `
            "INSTRUMENTATION_PACKAGE")) `
        "F8 production instrumentation package is rejected"
    $wrongTestClass = Test-HarnessInstrumentationManifest `
        -InstrumentationPackage $contract.TestApplicationId `
        -TargetPackage $contract.ApplicationId `
        -RunnerClass $contract.InstrumentationRunner `
        -TestClass "id.mfahmifauzy.tuntas.data.sync.SomeOtherTest"
    Assert-True (-not $wrongTestClass.Accepted -and
        (Test-ReasonsContain $wrongTestClass.Reasons "TEST_CLASS")) `
        "F9 any test class other than the exact harness class is rejected"
    $missingBlock = Read-HarnessInstrumentationManifestText `
        -Text "E: application (line=1)"
    Assert-True (-not $missingBlock.Found) `
        "F10 missing instrumentation block is not accepted"

    # G. Generated merged manifest identities.
    $harnessManifestText = @(
        '<manifest package="id.mfahmifauzy.tuntas.syncruntimeharness">',
        '<application android:name="id.mfahmifauzy.tuntas.harness.SyncRuntimeHarnessApplication">',
        '<meta-data android:name="androidx.emoji2.text.EmojiCompatInitializer" />',
        '<meta-data android:name="androidx.lifecycle.ProcessLifecycleInitializer" />',
        '<meta-data android:name="androidx.profileinstaller.ProfileInstallerInitializer" />',
        "</application></manifest>"
    ) -join "`n"
    $validHarnessManifest = Test-HarnessMergedManifestText -Text $harnessManifestText
    Assert-True $validHarnessManifest.Accepted `
        "G1 harness merged manifest without WorkManager is accepted"
    $registeredHarnessManifest = $harnessManifestText -replace "</application>",
        '<meta-data android:name="androidx.work.WorkManagerInitializer" /></application>'
    $workManagerManifest = Test-HarnessMergedManifestText -Text $registeredHarnessManifest
    Assert-True (-not $workManagerManifest.Accepted -and
        (Test-ReasonsContain $workManagerManifest.Reasons `
            "WORK_MANAGER_INITIALIZER_PRESENT")) `
        "G2 harness manifest retaining WorkManager initialization is rejected"
    $missingEmojiManifest = $harnessManifestText -replace
        '<meta-data android:name="androidx.emoji2.text.EmojiCompatInitializer" />', ""
    $missingEmoji = Test-HarnessMergedManifestText -Text $missingEmojiManifest
    Assert-True (-not $missingEmoji.Accepted -and
        (Test-ReasonsContain $missingEmoji.Reasons "EMOJI_INITIALIZER_MISSING")) `
        "G3 harness manifest dropping an unrelated initializer is rejected"
    $productionClassManifest = $harnessManifestText -replace
        "id.mfahmifauzy.tuntas.harness.SyncRuntimeHarnessApplication",
        "id.mfahmifauzy.tuntas.TuntasApplication"
    $productionClass = Test-HarnessMergedManifestText -Text $productionClassManifest
    Assert-True (-not $productionClass.Accepted -and
        (Test-ReasonsContain $productionClass.Reasons `
            "PRODUCTION_APPLICATION_CLASS_PRESENT")) `
        "G4 harness manifest retaining the production application class is rejected"
    $wrongPackageManifest = $harnessManifestText -replace
        'package="id.mfahmifauzy.tuntas.syncruntimeharness"',
        'package="id.mfahmifauzy.tuntas"'
    $wrongHarnessPackage = Test-HarnessMergedManifestText -Text $wrongPackageManifest
    Assert-True (-not $wrongHarnessPackage.Accepted -and
        (Test-ReasonsContain $wrongHarnessPackage.Reasons "HARNESS_PACKAGE")) `
        "G5 harness manifest with the production package is rejected"
    $launcherManifest = $harnessManifestText -replace "</application>",
        '<activity android:name="id.mfahmifauzy.tuntas.MainActivity"><intent-filter><category android:name="android.intent.category.LAUNCHER" /></intent-filter></activity></application>'
    $launcherCheck = Test-HarnessMergedManifestText -Text $launcherManifest
    Assert-True (-not $launcherCheck.Accepted -and
        (Test-ReasonsContain $launcherCheck.Reasons "PRODUCTION_LAUNCHER_PRESENT")) `
        "G6 harness manifest retaining the production launcher is rejected"

    $debugManifestText = @(
        '<manifest package="id.mfahmifauzy.tuntas">',
        '<application android:name="id.mfahmifauzy.tuntas.TuntasApplication">',
        '<meta-data android:name="androidx.work.WorkManagerInitializer" />',
        '<activity android:name="id.mfahmifauzy.tuntas.MainActivity">',
        '<category android:name="android.intent.category.LAUNCHER" />',
        "</activity></application></manifest>"
    ) -join "`n"
    $validDebugManifest = Test-ProductionMergedManifestText -Text $debugManifestText
    Assert-True $validDebugManifest.Accepted `
        "G7 production debug merged manifest is accepted"
    $debugWithoutWorkManager = $debugManifestText -replace
        '<meta-data android:name="androidx.work.WorkManagerInitializer" />', ""
    $missingDebugWorkManager = Test-ProductionMergedManifestText `
        -Text $debugWithoutWorkManager
    Assert-True (-not $missingDebugWorkManager.Accepted -and
        (Test-ReasonsContain $missingDebugWorkManager.Reasons `
            "WORK_MANAGER_INITIALIZER_MISSING")) `
        "G8 production manifest without WorkManager initialization is rejected"
    $harnessIdentityInDebug = Test-ProductionMergedManifestText `
        -Text ($debugManifestText -replace "</manifest>",
            '<meta-data android:name="id.mfahmifauzy.tuntas.syncruntimeharness" /></manifest>')
    Assert-True (-not $harnessIdentityInDebug.Accepted -and
        (Test-ReasonsContain $harnessIdentityInDebug.Reasons `
            "HARNESS_IDENTITY_PRESENT")) `
        "G9 production manifest leaking harness identity is rejected"

    $harnessManifestDirectory = Join-Path $sandbox `
        "android\app\build\intermediates\merged_manifests\syncRuntimeHarness\processSyncRuntimeHarnessManifest"
    New-Item -ItemType Directory -Path $harnessManifestDirectory -Force | Out-Null
    Set-Content -LiteralPath (Join-Path $harnessManifestDirectory "AndroidManifest.xml") `
        -Value $harnessManifestText -Encoding UTF8
    $readHarnessManifest = Read-HarnessMergedManifestText `
        -RepositoryRoot $sandbox -Kind "Harness"
    Assert-Contains $readHarnessManifest $contract.ApplicationId `
        "G10 generated harness merged manifest is selected exactly"
    Remove-Item -LiteralPath (Join-Path $harnessManifestDirectory "AndroidManifest.xml")
    Assert-Throws {
        Read-HarnessMergedManifestText -RepositoryRoot $sandbox -Kind "Harness"
    } -Name "G11 missing merged manifest is rejected"
    Set-Content -LiteralPath (Join-Path $harnessManifestDirectory "AndroidManifest.xml") `
        -Value $harnessManifestText -Encoding UTF8
    $ambiguousDirectory = Join-Path $harnessManifestDirectory "second"
    New-Item -ItemType Directory -Path $ambiguousDirectory -Force | Out-Null
    Set-Content -LiteralPath (Join-Path $ambiguousDirectory "AndroidManifest.xml") `
        -Value $harnessManifestText -Encoding UTF8
    Assert-Throws {
        Read-HarnessMergedManifestText -RepositoryRoot $sandbox -Kind "Harness"
    } -Name "G12 ambiguous merged manifest is rejected"
    Remove-Item -LiteralPath (Join-Path $harnessManifestDirectory "AndroidManifest.xml")
    Remove-Item -LiteralPath $ambiguousDirectory -Recurse -Force

    $productionSourcePath = Join-Path $repositoryRoot `
        "android\app\src\main\AndroidManifest.xml"
    $productionSourceText = Get-Content -LiteralPath $productionSourcePath -Raw
    $productionSourceHash = (
        Get-FileHash -LiteralPath $productionSourcePath -Algorithm SHA256
    ).Hash
    $validProductionSource = Test-ProductionSourceManifest `
        -Text $productionSourceText -Sha256 $productionSourceHash
    Assert-True $validProductionSource.Accepted `
        "G13 production source manifest baseline is accepted"
    $wrongProductionSource = Test-ProductionSourceManifest `
        -Text $productionSourceText -Sha256 ("0" * 64)
    Assert-True (-not $wrongProductionSource.Accepted -and
        (Test-ReasonsContain $wrongProductionSource.Reasons `
            "PRODUCTION_MANIFEST_HASH")) `
        "G14 changed production source manifest hash is rejected"

    $buildGradlePath = Join-Path $repositoryRoot "android\app\build.gradle.kts"
    $buildGradleText = Get-Content -LiteralPath $buildGradlePath -Raw
    $validBuildConfiguration = Test-HarnessBuildConfiguration -Text $buildGradleText
    Assert-True $validBuildConfiguration.Accepted `
        "G15 harness variant and property-gated test build are accepted"
    $ungatedBuildConfiguration = $buildGradleText -replace
        "if \(syncRuntimeHarnessTestBuild\) \{", "if (true) {"
    $ungatedBuild = Test-HarnessBuildConfiguration -Text $ungatedBuildConfiguration
    Assert-True (-not $ungatedBuild.Accepted -and
        (Test-ReasonsContain $ungatedBuild.Reasons `
            "HARNESS_TEST_BUILD_NOT_GATED")) `
        "G16 unconditional harness test build type is rejected"

    # H. Device selection and evidence safety.
    $usbInventoryText = @(
        "List of devices attached",
        "$script:syntheticSerial`tdevice usb:1-1 product:KM7 model:KM7 device:KM7 transport_id:1",
        ""
    ) -join "`r`n"
    $usbInventory = Read-AdbDeviceInventory -Stdout $usbInventoryText `
        -AuthorizedSerial $null
    Assert-True $usbInventory.Accepted "H1 exactly one authorized USB device is accepted"
    Assert-Equal $usbInventory.DiscoveredSerial $script:syntheticSerial `
        "H1b discovered serial is retained internally"
    $zeroInventory = Read-AdbDeviceInventory -Stdout (@(
        "List of devices attached",
        ""
    ) -join "`r`n")
    Assert-True (-not $zeroInventory.Accepted -and
        $zeroInventory.ReasonCode -eq "NO_DEVICE") `
        "H1c zero connected devices cause a safe block"
    $unauthorizedInventory = Read-AdbDeviceInventory -Stdout (@(
        "List of devices attached",
        "$script:syntheticSerial`tunauthorized usb:1-1 transport_id:1",
        ""
    ) -join "`r`n")
    Assert-True (-not $unauthorizedInventory.Accepted -and
        $unauthorizedInventory.ReasonCode -eq "UNAUTHORIZED_DEVICE") `
        "H1d unauthorized device state causes a safe block"
    $duplicateInventoryText = @(
        "List of devices attached",
        "$script:syntheticSerial`tdevice usb:1-1 transport_id:1",
        "$script:otherSyntheticSerial`tdevice usb:1-2 transport_id:2",
        ""
    ) -join "`r`n"
    $duplicateInventory = Read-AdbDeviceInventory -Stdout $duplicateInventoryText
    Assert-True (-not $duplicateInventory.Accepted -and
        $duplicateInventory.ReasonCode -eq "DEVICE_COUNT") `
        "H2 duplicate device selection is rejected"
    $missingUsbInventory = Read-AdbDeviceInventory -Stdout (@(
        "List of devices attached",
        "$script:syntheticSerial`tdevice transport_id:1",
        ""
    ) -join "`r`n")
    Assert-True (-not $missingUsbInventory.Accepted -and
        $missingUsbInventory.ReasonCode -eq "TRANSPORT_NOT_USB") `
        "H3 non-USB transport is rejected"
    Assert-True (Test-PreflightRejectedSerialPattern -Serial "emulator-5554") `
        "H4 emulator serial is rejected before inventory"
    Assert-True (Test-PreflightRejectedSerialPattern -Serial "192.168.1.50:5555") `
        "H5 wireless ADB serial is rejected before inventory"

    $acceptedIdentity = Test-PhysicalDeviceIdentity `
        -Manufacturer "TECNO" -Model "KM7" -AndroidRelease "15" `
        -ApiLevel "35" -BootCompleted "1"
    Assert-True $acceptedIdentity.Accepted "H6 TECNO KM7 Android 15 API 35 is accepted"
    $wrongManufacturer = Test-PhysicalDeviceIdentity `
        -Manufacturer "SAMSUNG" -Model "KM7" -AndroidRelease "15" `
        -ApiLevel "35" -BootCompleted "1"
    Assert-True (-not $wrongManufacturer.Accepted -and
        (Test-ReasonsContain $wrongManufacturer.Reasons "MANUFACTURER")) `
        "H7 incorrect manufacturer is rejected"
    $wrongModel = Test-PhysicalDeviceIdentity `
        -Manufacturer "TECNO" -Model "PIXEL" -AndroidRelease "15" `
        -ApiLevel "35" -BootCompleted "1"
    Assert-True (-not $wrongModel.Accepted -and
        (Test-ReasonsContain $wrongModel.Reasons "MODEL")) `
        "H8 incorrect model is rejected"
    $wrongRelease = Test-PhysicalDeviceIdentity `
        -Manufacturer "TECNO" -Model "KM7" -AndroidRelease "14" `
        -ApiLevel "35" -BootCompleted "1"
    Assert-True (-not $wrongRelease.Accepted -and
        (Test-ReasonsContain $wrongRelease.Reasons "ANDROID_RELEASE")) `
        "H9 incorrect Android release is rejected"
    $wrongApi = Test-PhysicalDeviceIdentity `
        -Manufacturer "TECNO" -Model "KM7" -AndroidRelease "15" `
        -ApiLevel "34" -BootCompleted "1"
    Assert-True (-not $wrongApi.Accepted -and
        (Test-ReasonsContain $wrongApi.Reasons "API_LEVEL")) `
        "H10 incorrect API level is rejected"
    $incompleteBoot = Test-PhysicalDeviceIdentity `
        -Manufacturer "TECNO" -Model "KM7" -AndroidRelease "15" `
        -ApiLevel "35" -BootCompleted "0"
    Assert-True (-not $incompleteBoot.Accepted -and
        (Test-ReasonsContain $incompleteBoot.Reasons "BOOT_COMPLETED")) `
        "H11 incomplete boot is rejected"

    $attemptId = New-PreflightAttemptId
    Assert-True ($attemptId -match "^\d{8}T\d{9}Z$") `
        "H12 evidence attempt identifier is a timestamp"
    $evidence = Initialize-PreflightEvidenceDirectory `
        -RepositoryRoot $sandbox -AttemptId $attemptId
    $redactionObject = [pscustomobject]@{
        serial = $script:syntheticSerial
        nested = @{ command = "adb -s $script:syntheticSerial shell getprop" }
    }
    Write-PreflightJsonEvidence -Path (
        Join-Path $evidence.OutputDirectory "device-redaction.json"
    ) -InputObject $redactionObject -EvidenceDirectory $evidence.OutputDirectory `
        -EvidenceRoot $evidence.EvidenceRoot `
        -SensitiveValues @($script:syntheticSerial)
    Write-PreflightEvent -EventLogPath $evidence.EventLogPath `
        -EvidenceDirectory $evidence.OutputDirectory `
        -EvidenceRoot $evidence.EvidenceRoot `
        -Event "redaction-test" -Name "synthetic" `
        -Data @{ serial = $script:syntheticSerial } `
        -SensitiveValues @($script:syntheticSerial)
    $persistedEvidence = @(
        Get-ChildItem -LiteralPath $evidence.OutputDirectory -File |
            Get-Content -Raw
    ) -join "`n"
    Assert-NotContains $persistedEvidence $script:syntheticSerial `
        "H13 raw synthetic serial is redacted before persistence"
    Assert-Contains $persistedEvidence "DEVICE-01" `
        "H14 deterministic device alias is persisted"
    Assert-Throws {
        Initialize-PreflightEvidenceDirectory -RepositoryRoot $sandbox `
            -AttemptId $attemptId
    } -Name "H15 existing evidence attempt directory is not reused"
    Assert-Throws {
        Resolve-PreflightEvidencePath -RepositoryRoot $sandbox `
            -RelativePath "..\escape"
    } -Name "H16 evidence path traversal is rejected"
    Assert-Throws {
        Resolve-PreflightEvidencePath -RepositoryRoot $sandbox `
            -RelativePath "\\server\share\outside.json"
    } -Name "H17 UNC evidence path is rejected"
    Assert-Throws {
        Resolve-PreflightEvidencePath -RepositoryRoot $sandbox `
            -RelativePath (Join-Path $sandbox "outside.json")
    } -Name "H18 absolute evidence path is rejected"

    # I. Stage separation and command planning.
    $preflightPlan = Get-HarnessStagePlan -Stage "Preflight" -OwnerApproved
    Assert-True $preflightPlan.Accepted "I1 approved preflight stage is accepted"
    Assert-True (-not $preflightPlan.InstallsApks) `
        "I2 preflight stage does not install APKs"
    Assert-True (-not $preflightPlan.LaunchesInstrumentation) `
        "I3 preflight stage does not launch instrumentation"
    $preflightArguments = Get-FlattenedArguments -Commands $preflightPlan.Commands
    Assert-NotContains $preflightArguments "install" `
        "I4 preflight command plan has no install command"
    Assert-NotContains $preflightArguments "instrument" `
        "I5 preflight command plan has no instrumentation command"
    $unapprovedPlan = Get-HarnessStagePlan -Stage "Preflight"
    Assert-True (-not $unapprovedPlan.Accepted -and
        $unapprovedPlan.Reason -eq "OWNER_APPROVAL_REQUIRED") `
        "I6 missing owner approval is rejected"
    Assert-Equal @($unapprovedPlan.Commands).Count 0 `
        "I7 unapproved plan contains no executable commands"
    $unapprovedInstrumentation = Get-HarnessStagePlan -Stage "Instrumentation"
    Assert-True (-not $unapprovedInstrumentation.Accepted) `
        "I8 instrumentation without owner approval is rejected"

    $instrumentationPlan = Get-HarnessStagePlan -Stage "Instrumentation" `
        -OwnerApproved
    Assert-True $instrumentationPlan.Accepted `
        "I9 approved instrumentation stage is accepted"
    Assert-True $instrumentationPlan.InstallsApks `
        "I10 instrumentation stage installs APKs"
    Assert-True $instrumentationPlan.LaunchesInstrumentation `
        "I11 instrumentation stage launches instrumentation"
    $installCommands = @($instrumentationPlan.Commands |
        Where-Object { $_.Name -like "install-*" })
    Assert-Equal $installCommands.Count 2 `
        "I12 instrumentation stage has exactly two install commands"
    Assert-True (@($installCommands | Where-Object {
        @($_.Arguments) -notcontains "-r"
    }).Count -eq 0) `
        "I13 every install command uses only the replace flag"
    Assert-True (@($installCommands | Where-Object {
        @($_.Arguments) -notcontains "{HARNESS_APPLICATION_APK}" -and
        @($_.Arguments) -notcontains "{HARNESS_INSTRUMENTATION_APK}"
    }).Count -eq 0) `
        "I14 install commands reference only canonical harness placeholders"
    $instrumentationCommand = @($instrumentationPlan.Commands |
        Where-Object { $_.Name -eq "instrument-harness-preflight" })
    Assert-Equal $instrumentationCommand.Count 1 `
        "I15 instrumentation stage has exactly one instrumentation command"
    $instrumentationArguments = Get-FlattenedArguments -Commands $instrumentationCommand
    Assert-Contains $instrumentationArguments $contract.InstrumentationClass `
        "I16 only the exact harness test class is eligible"
    Assert-Contains $instrumentationArguments `
        "$($contract.TestApplicationId)/$($contract.InstrumentationRunner)" `
        "I17 instrumentation invokes the harness test package and runner"
    Assert-NotContains $instrumentationArguments `
        "$($contract.NormalDebugApplicationId)/" `
        "I18 instrumentation command never targets the production application"
    Assert-NotContains $instrumentationArguments `
        $contract.NormalDebugTestApplicationId `
        "I19 instrumentation command never names the production test package"
    Assert-NotContains $instrumentationArguments "SomeOtherTest" `
        "I20 instrumentation command contains no alternate test class"
    $allPlanArguments = (Get-FlattenedArguments -Commands $preflightPlan.Commands) +
        " " + (Get-FlattenedArguments -Commands $instrumentationPlan.Commands)
    foreach ($forbidden in @(
            "uninstall", "clear", "wipe", "reset", "shell rm", "kill-server")) {
        Assert-NotContains $allPlanArguments $forbidden `
            "I21 permitted command plan contains no '$forbidden' operation"
    }

    # J. Static runner implementation safeguards.
    $runnerPath = Join-Path $repositoryRoot `
        "scripts\Invoke-SyncRuntimeHarnessPreflight.ps1"
    $runnerText = Get-Content -LiteralPath $runnerPath -Raw
    $helperText = Get-Content -LiteralPath $helperPath -Raw
    Assert-Contains $runnerText "SyncRuntimeHarnessPreflight.Common.ps1" `
        "J1 runner loads the harness-only helper"
    Assert-Contains $runnerText "Get-HarnessStagePlan" `
        "J2 runner executes only the explicit stage plan"
    Assert-Contains $runnerText "ConfirmOwnerApprovedPreflight" `
        "J3 runner requires owner preflight approval"
    Assert-Contains $runnerText "ConfirmOwnerApprovedInstrumentation" `
        "J4 runner requires separate instrumentation approval"
    Assert-NotContains $runnerText "[string]`$AuthorizedSerial" `
        "J5 runner never declares an owner-provided authorized serial parameter"
    Assert-NotContains $runnerText "Read-Host" `
        "J5b runner never requests the serial from the owner"
    Assert-Contains $runnerText "AdbPath" `
        "J6 runner requires an explicit ADB executable path"
    Assert-True (
        (Test-PreflightRejectedSerialPattern -Serial "emulator-5554") -and
        (Test-PreflightRejectedSerialPattern -Serial "192.168.1.50:5555")
    ) "J7 shared inventory validation rejects emulator and wireless serials"
    Assert-Contains $runnerText "Read-AdbDeviceInventory" `
        "J8 runner requires exactly one authorized USB device"
    Assert-Contains $runnerText "Test-PhysicalDeviceIdentity" `
        "J9 runner validates the TECNO KM7 Android 15 API 35 identity"
    Assert-Contains $runnerText "Save-PreflightProcessEvidence" `
        "J10 runner uses audited redacted process evidence"
    Assert-Contains $runnerText "SensitiveValues" `
        "J11 runner supplies serial redaction to evidence writes"
    Assert-NotContains $runnerText "app-debug.apk" `
        "J12 runner has no normal debug APK path"
    Assert-NotContains $runnerText `
        "SyncRuntimePhysicalIsolationPreflightInstrumentedTest" `
        "J13 runner cannot invoke the legacy production-bound test"
    Assert-NotContains $runnerText "connectedDebugAndroidTest" `
        "J14 runner cannot invoke connected instrumentation tasks"
    Assert-NotContains $runnerText "manageDevices" `
        "J15 runner cannot invoke managed-device tasks"
    Assert-NotContains $runnerText "--continue" `
        "J16 runner cannot bypass failures with --continue"
    Assert-NotContains $runnerText "Start-Process" `
        "J17 runner uses the audited process capture helper"
    foreach ($forbidden in @(
            "uninstall", "pm clear", "wipe", "reset", "shell rm", "kill-server")) {
        Assert-NotContains $runnerText $forbidden `
            "J18 runner source contains no '$forbidden' operation"
    }
    Assert-Contains $helperText $contract.ApplicationId `
        "J19 helper pins the exact harness application ID"
    Assert-Contains $helperText $contract.TestApplicationId `
        "J20 helper pins the exact harness test package"
    Assert-Contains $helperText $contract.InstrumentationClass `
        "J21 helper pins the exact harness test class"
    Assert-Contains $helperText $contract.InstrumentationRunner `
        "J22 helper pins the exact instrumentation runner"
    Assert-Contains $helperText $expectedCertificate `
        "J23 helper pins the expected debug certificate"
    Assert-NotContains $helperText "build\outputs\apk\debug" `
        "J24 helper has no normal debug APK path"
    Assert-NotContains $helperText "16,384" `
        "J25 helper imposes no emulator-oriented 16 GiB threshold"
    Assert-NotContains $runnerText "16,384" `
        "J26 runner imposes no emulator-oriented 16 GiB threshold"

    foreach ($scriptPath in @($helperPath, $runnerPath, $PSCommandPath)) {
        $tokens = $null
        $parseErrors = $null
        [System.Management.Automation.Language.Parser]::ParseFile(
            $scriptPath, [ref]$tokens, [ref]$parseErrors
        ) | Out-Null
        Assert-Equal @($parseErrors).Count 0 `
            "J27 PowerShell syntax is valid for $(Split-Path $scriptPath -Leaf)"
    }

    # K. Host-resource assessment without an invented threshold.
    $hostAssessment = New-HarnessHostResourceAssessment `
        -TotalPhysicalBytes 8589934592 -AvailablePhysicalBytes 2147483648 `
        -CommittedBytes 4294967296 -CommitLimitBytes 12884901888 `
        -Disks @([pscustomobject]@{ volume = "C:"; freeBytes = 107374182400 })
    Assert-Equal $hostAssessment.readiness "UNVERIFIED" `
        "K1 measured host readiness remains unverified"
    Assert-True (-not $hostAssessment.thresholdEstablished) `
        "K2 no unapproved host threshold is established"
    Assert-Equal $hostAssessment.memoryRecommendation "NONE" `
        "K3 no memory recommendation is invented"
    $unmeasuredHost = New-HarnessHostResourceAssessment `
        -TotalPhysicalBytes 0 -AvailablePhysicalBytes 0 `
        -CommittedBytes 0 -CommitLimitBytes 0
    Assert-Equal $unmeasuredHost.readiness "UNMEASURED" `
        "K4 unavailable host measurements are classified as unmeasured"

    # L. Owning report and status documents must not claim runtime success.
    $a10ReportPath = Join-Path $repositoryRoot `
        "docs\reports\PHASE_02D_5A_10_HARNESS_ISOLATION_REPORT.md"
    $a10ReportText = Get-Content -LiteralPath $a10ReportPath -Raw
    Assert-Contains $a10ReportText "syncRuntimeHarness" `
        "L1 A.10 harness report is present"
    Assert-Contains $a10ReportText $contract.ApplicationId `
        "L2 A.10 report records the harness application ID"
} finally {
    if (Test-Path -LiteralPath $sandbox) {
        Remove-Item -LiteralPath $sandbox -Recurse -Force -ErrorAction SilentlyContinue
    }
}

if ($script:failureCount -gt 0) {
    Write-Host "HARNESS RUNNER TESTS FAILED: $script:failureCount failure(s) out of $script:assertionCount assertion(s)." `
        -ForegroundColor Red
    exit 1
}
Write-Host "HARNESS RUNNER TESTS PASSED: $script:assertionCount assertions, 0 failures." `
    -ForegroundColor Green
exit 0
