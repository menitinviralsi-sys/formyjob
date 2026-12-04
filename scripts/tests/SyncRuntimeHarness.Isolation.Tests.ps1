# TUNTAS sync runtime harness isolation static checks.
#
# These checks are deterministic and local. They do not invoke ADB, Gradle,
# emulators, instrumentation, WorkManager, the backend, or a device. They inspect
# the approved harness source/manifests and the merged manifests produced by the
# permitted build tasks.

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$androidRoot = Join-Path $repoRoot "android"
$appRoot = Join-Path $androidRoot "app"
$mainManifestPath = Join-Path $appRoot "src\main\AndroidManifest.xml"
$harnessManifestPath = Join-Path $appRoot "src\syncRuntimeHarness\AndroidManifest.xml"
$harnessApplicationPath = Join-Path $appRoot `
    "src\syncRuntimeHarness\java\id\mfahmifauzy\tuntas\harness\SyncRuntimeHarnessApplication.java"
$buildGradlePath = Join-Path $appRoot "build.gradle.kts"
$harnessTestPath = Join-Path $appRoot `
    "src\androidTest\java\id\mfahmifauzy\tuntas\data\sync\SyncRuntimeHarnessIsolationPreflightInstrumentedTest.java"
$testDependenciesPath = Join-Path $appRoot `
    "src\androidTest\java\id\mfahmifauzy\tuntas\data\sync\SyncRuntimeWorkerTestDependencies.java"
$testSchedulerPath = Join-Path $appRoot `
    "src\androidTest\java\id\mfahmifauzy\tuntas\data\sync\SyncRuntimeTestScheduler.java"
$testWorkerFactoryPath = Join-Path $appRoot `
    "src\androidTest\java\id\mfahmifauzy\tuntas\data\sync\SyncRuntimeTestWorkerFactory.java"
$workManagerFixturePath = Join-Path $appRoot `
    "src\androidTest\java\id\mfahmifauzy\tuntas\data\sync\SyncRuntimeWorkManagerFixture.java"

$script:assertionCount = 0
$script:failureCount = 0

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
    $script:assertionCount++
    if ($Actual -ne $Expected) {
        $script:failureCount++
        Write-Host "FAIL: $Name (expected '$Expected', actual '$Actual')" -ForegroundColor Red
    } else {
        Write-Host "PASS: $Name" -ForegroundColor Green
    }
}

function Assert-Contains {
    param(
        [AllowEmptyString()]
        [string]$Text,
        [Parameter(Mandatory = $true)]
        [string]$Needle,
        [Parameter(Mandatory = $true)]
        [string]$Name
    )
    Assert-True ($Text.Contains($Needle)) $Name
}

function Assert-NotContains {
    param(
        [AllowEmptyString()]
        [string]$Text,
        [Parameter(Mandatory = $true)]
        [string]$Needle,
        [Parameter(Mandatory = $true)]
        [string]$Name
    )
    Assert-True (-not $Text.Contains($Needle)) $Name
}

function Get-RequiredText {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path,
        [Parameter(Mandatory = $true)]
        [string]$Name
    )
    Assert-True (Test-Path -LiteralPath $Path -PathType Leaf) "$Name exists"
    if (-not (Test-Path -LiteralPath $Path -PathType Leaf)) {
        return ""
    }
    return Get-Content -LiteralPath $Path -Raw
}

function Get-MergedManifestText {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Variant,
        [Parameter(Mandatory = $true)]
        [string]$Name
    )
    $root = Join-Path $appRoot "build\intermediates\merged_manifests\$Variant"
    $files = @()
    if (Test-Path -LiteralPath $root -PathType Container) {
        $files = @(Get-ChildItem -LiteralPath $root -Recurse -Filter "AndroidManifest.xml" -File)
    }
    Assert-True ($files.Count -ge 1) "$Name merged manifest exists"
    if ($files.Count -eq 0) {
        return ""
    }
    $selected = $files | Sort-Object FullName | Select-Object -First 1
    Write-Host "INFO: $Name merged manifest: $($selected.FullName)"
    return Get-Content -LiteralPath $selected.FullName -Raw
}

function Get-MergedTestManifestText {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Variant,
        [Parameter(Mandatory = $true)]
        [string]$Name
    )
    $root = Join-Path $appRoot "build\intermediates\merged_manifest\$Variant"
    $files = @()
    if (Test-Path -LiteralPath $root -PathType Container) {
        $files = @(Get-ChildItem -LiteralPath $root -Recurse -Filter "AndroidManifest.xml" -File)
    }
    Assert-True ($files.Count -ge 1) "$Name merged test manifest exists"
    if ($files.Count -eq 0) {
        return ""
    }
    $selected = $files | Sort-Object FullName | Select-Object -First 1
    Write-Host "INFO: $Name merged test manifest: $($selected.FullName)"
    return Get-Content -LiteralPath $selected.FullName -Raw
}

$gradleText = Get-RequiredText -Path $buildGradlePath -Name "app build.gradle.kts"
$mainManifestText = Get-RequiredText -Path $mainManifestPath -Name "production source manifest"
$harnessManifestText = Get-RequiredText -Path $harnessManifestPath -Name "harness source manifest"
$harnessApplicationText = Get-RequiredText -Path $harnessApplicationPath `
    -Name "harness application source"
$harnessTestText = Get-RequiredText -Path $harnessTestPath -Name "harness preflight test source"
$testDependenciesText = Get-RequiredText -Path $testDependenciesPath `
    -Name "shared test dependencies source"
$testSchedulerText = Get-RequiredText -Path $testSchedulerPath -Name "test scheduler source"
$testWorkerFactoryText = Get-RequiredText -Path $testWorkerFactoryPath `
    -Name "test WorkerFactory source"
$workManagerFixtureText = Get-RequiredText -Path $workManagerFixturePath `
    -Name "test WorkManager fixture source"

# Production source manifest invariants.
$mainManifestHash = ""
if (Test-Path -LiteralPath $mainManifestPath -PathType Leaf) {
    $mainManifestHash = (Get-FileHash -LiteralPath $mainManifestPath -Algorithm SHA256).Hash
}
Assert-Equal $mainManifestHash `
    "B6CA5749F0CA017216771F9751E678963F1F0BA597630F409A49BB7E203F7F39" `
    "production source manifest hash is unchanged"
Assert-Contains $mainManifestText 'android:name=".TuntasApplication"' `
    "production manifest still uses TuntasApplication"
Assert-Contains $mainManifestText 'android.intent.category.LAUNCHER' `
    "production manifest still has its launcher activity"
Assert-NotContains $mainManifestText 'syncruntimeharness' `
    "production source manifest has no harness application ID"

# Variant/build configuration invariants.
Assert-Contains $gradleText 'applicationId = "id.mfahmifauzy.tuntas"' `
    "normal application ID is unchanged"
Assert-Contains $gradleText 'create("syncRuntimeHarness")' `
    "syncRuntimeHarness build type exists"
Assert-Contains $gradleText 'initWith(getByName("debug"))' `
    "harness build type initializes from debug"
Assert-Contains $gradleText 'applicationIdSuffix = ".syncruntimeharness"' `
    "harness application ID suffix is explicit"
Assert-Contains $gradleText 'signingConfig = signingConfigs.getByName("debug")' `
    "harness uses the debug signing configuration"
Assert-Contains $gradleText 'matchingFallbacks.add("debug")' `
    "harness build type has a debug dependency fallback"
Assert-Contains $gradleText 'providers.gradleProperty("syncRuntimeHarnessTestBuild")' `
    "harness test build selection is property-driven"
Assert-Contains $gradleText 'SyncRuntimeHarnessIsolationPreflightInstrumentedTest' `
    "harness preflight class filter is configured"
Assert-Contains $gradleText 'exclude("**/SyncWorkerLeaseRecoveryInstrumentedTest.java")' `
    "existing production-bound lease test remains gated out of harness builds"

$testBuildTypeCount = ([regex]::Matches(
    $gradleText,
    'testBuildType\s*=\s*"syncRuntimeHarness"'
)).Count
Assert-Equal $testBuildTypeCount 1 "harness test build type is declared exactly once"
$conditionalIndex = $gradleText.IndexOf('if (syncRuntimeHarnessTestBuild)')
$testBuildTypeIndex = $gradleText.IndexOf('testBuildType = "syncRuntimeHarness"')
Assert-True ($conditionalIndex -ge 0 -and $testBuildTypeIndex -gt $conditionalIndex) `
    "harness test build type is property-gated rather than the normal default"

$applicationIdSuffixCount = ([regex]::Matches(
    $gradleText,
    'applicationIdSuffix\s*=\s*"\.syncruntimeharness"'
)).Count
Assert-Equal $applicationIdSuffixCount 1 "only the harness build type changes application ID"

# Harness source manifest invariants.
Assert-Contains $harnessManifestText `
    'android:name="id.mfahmifauzy.tuntas.harness.SyncRuntimeHarnessApplication"' `
    "harness manifest uses the dedicated no-op application"
Assert-Contains $harnessManifestText 'tools:replace="android:name"' `
    "harness manifest explicitly replaces the production application class"
Assert-Contains $harnessManifestText 'android:name="androidx.work.WorkManagerInitializer"' `
    "harness manifest names the WorkManager initializer to remove"
Assert-NotContains $harnessManifestText 'EmojiCompatInitializer' `
    "harness manifest does not remove the EmojiCompat initializer"
Assert-NotContains $harnessManifestText 'ProcessLifecycleInitializer' `
    "harness manifest does not remove the ProcessLifecycle initializer"
Assert-NotContains $harnessManifestText 'ProfileInstallerInitializer' `
    "harness manifest does not remove the ProfileInstaller initializer"

$providerRemovalPattern =
    '(?s)<provider[^>]*android:name="androidx\.startup\.InitializationProvider"[^>]*tools:node="remove"'
Assert-True (-not [regex]::IsMatch($harnessManifestText, $providerRemovalPattern)) `
    "harness manifest does not remove the entire Startup provider"
$metadataRemovalMatches = [regex]::Matches(
    $harnessManifestText,
    '(?s)<meta-data\b[^>]*tools:node="remove"[^>]*>'
)
Assert-Equal $metadataRemovalMatches.Count 1 `
    "harness manifest removes exactly one metadata initializer"
if ($metadataRemovalMatches.Count -eq 1) {
    Assert-Contains $metadataRemovalMatches[0].Value 'androidx.work.WorkManagerInitializer' `
        "the only removed metadata initializer is WorkManager"
}

# Dedicated harness application invariants.
Assert-Contains $harnessApplicationText 'extends Application' `
    "harness application extends Android Application"
Assert-NotContains $harnessApplicationText 'TuntasApplication' `
    "harness application never references the production application"
Assert-NotContains $harnessApplicationText 'AppContainer' `
    "harness application never creates the production dependency graph"
Assert-NotContains $harnessApplicationText 'TokenVault' `
    "harness application never creates production session storage"
Assert-NotContains $harnessApplicationText 'SyncScheduler' `
    "harness application never creates production sync scheduling"
Assert-NotContains $harnessApplicationText 'WorkManager' `
    "harness application never initializes WorkManager"
Assert-NotContains $harnessApplicationText 'Room' `
    "harness application never initializes Room"

# Scheduler seam and test references.
Assert-Contains $testDependenciesText 'SyncWorkScheduler syncScheduler' `
    "shared test dependencies accept an explicit scheduler"
Assert-NotContains $testDependenciesText 'new SyncScheduler' `
    "shared test dependencies never construct the production scheduler"
Assert-NotContains $testDependenciesText 'WorkManager' `
    "shared test dependencies never reference WorkManager"
Assert-NotContains $testDependenciesText 'TuntasApplication' `
    "shared test dependencies never reference the production application"
Assert-NotContains $testDependenciesText 'AppContainer' `
    "shared test dependencies never use the production service locator"

Assert-Contains $testSchedulerText 'implements SyncWorkScheduler' `
    "test scheduler implements the scheduler boundary"
Assert-NotContains $testSchedulerText 'WorkManager' `
    "test scheduler never references WorkManager"
Assert-NotContains $testSchedulerText 'SyncScheduler' `
    "test scheduler never references the production scheduler"

Assert-Contains $testWorkerFactoryText 'new SyncWorker(appContext, workerParameters, dependencies)' `
    "test WorkerFactory uses the isolated SyncWorker constructor"
Assert-NotContains $testWorkerFactoryText 'TuntasApplication' `
    "test WorkerFactory never references the production application"
Assert-NotContains $testWorkerFactoryText 'AppContainer' `
    "test WorkerFactory never uses the production service locator"

Assert-Contains $workManagerFixtureText 'TestWorkManagerImplKt.createTestWorkManagerImpl' `
    "WorkManager fixture creates an explicit isolated test instance"
Assert-NotContains $workManagerFixtureText 'WorkManager.getInstance' `
    "WorkManager fixture never reads the process-global singleton"
Assert-NotContains $workManagerFixtureText 'new SyncScheduler' `
    "WorkManager fixture never constructs the production scheduler"

Assert-Contains $harnessTestText 'SyncRuntimeHarnessApplication' `
    "harness preflight verifies the dedicated application"
Assert-Contains $harnessTestText 'androidx.work.WorkManagerInitializer' `
    "harness preflight verifies the WorkManager initializer is absent"
Assert-Contains $harnessTestText 'new SyncRuntimeWorkManagerFixture' `
    "harness preflight creates the explicit isolated WorkManager"
Assert-Contains $harnessTestText 'new SyncRuntimeTestScheduler' `
    "harness preflight uses the non-production scheduler"
Assert-NotContains $harnessTestText 'WorkManager.getInstance' `
    "harness preflight never reads the process-global singleton"
Assert-NotContains $harnessTestText 'new SyncScheduler' `
    "harness preflight never constructs the production scheduler"
Assert-NotContains $harnessTestText 'AppContainer' `
    "harness preflight never uses the production service locator"
Assert-NotContains $harnessTestText 'TokenVault' `
    "harness preflight never uses production session storage"
Assert-NotContains $harnessTestText 'TuntasApplication' `
    "harness preflight never references the production application"

# Merged manifest invariants.
$debugManifestText = Get-MergedManifestText -Variant "debug" -Name "debug"
$releaseManifestText = Get-MergedManifestText -Variant "release" -Name "release"
$harnessMergedText = Get-MergedManifestText -Variant "syncRuntimeHarness" `
    -Name "harness"
$harnessTestManifestText = Get-MergedTestManifestText `
    -Variant "syncRuntimeHarnessAndroidTest" -Name "harness"

Assert-Contains $debugManifestText 'package="id.mfahmifauzy.tuntas"' `
    "merged debug manifest keeps the production application ID"
Assert-Contains $debugManifestText `
    'android:name="id.mfahmifauzy.tuntas.TuntasApplication"' `
    "merged debug manifest keeps TuntasApplication"
Assert-Contains $debugManifestText 'android:name="androidx.work.WorkManagerInitializer"' `
    "merged debug manifest keeps normal WorkManager initialization"
Assert-Contains $releaseManifestText 'package="id.mfahmifauzy.tuntas"' `
    "merged release manifest keeps the production application ID"
Assert-Contains $releaseManifestText `
    'android:name="id.mfahmifauzy.tuntas.TuntasApplication"' `
    "merged release manifest keeps TuntasApplication"
Assert-Contains $releaseManifestText 'android:name="androidx.work.WorkManagerInitializer"' `
    "merged release manifest keeps normal WorkManager initialization"

Assert-Contains $harnessMergedText `
    'package="id.mfahmifauzy.tuntas.syncruntimeharness"' `
    "merged harness manifest uses the distinct application ID"
Assert-Contains $harnessMergedText `
    'android:name="id.mfahmifauzy.tuntas.harness.SyncRuntimeHarnessApplication"' `
    "merged harness manifest uses the dedicated application"
Assert-NotContains $harnessMergedText 'android:name="androidx.work.WorkManagerInitializer"' `
    "merged harness manifest removes the WorkManager initializer"
Assert-Contains $harnessMergedText 'androidx.emoji2.text.EmojiCompatInitializer' `
    "merged harness manifest preserves EmojiCompat initialization"
Assert-Contains $harnessMergedText 'androidx.lifecycle.ProcessLifecycleInitializer' `
    "merged harness manifest preserves ProcessLifecycle initialization"
Assert-Contains $harnessMergedText 'androidx.profileinstaller.ProfileInstallerInitializer' `
    "merged harness manifest preserves ProfileInstaller initialization"
Assert-NotContains $harnessMergedText 'id.mfahmifauzy.tuntas.TuntasApplication' `
    "merged harness manifest never retains the production application"

Assert-Contains $harnessTestManifestText `
    'package="id.mfahmifauzy.tuntas.syncruntimeharness.test"' `
    "merged harness test manifest uses the distinct instrumentation application ID"
Assert-Contains $harnessTestManifestText `
    'android:targetPackage="id.mfahmifauzy.tuntas.syncruntimeharness"' `
    "merged harness test manifest targets the harness application"
Assert-Contains $harnessTestManifestText `
    'androidx.test.runner.AndroidJUnitRunner' `
    "merged harness test manifest uses the approved instrumentation runner"
Assert-NotContains $harnessTestManifestText `
    'android:targetPackage="id.mfahmifauzy.tuntas"' `
    "merged harness test manifest never targets the production application"

Write-Host ""
Write-Host "Assertions: $script:assertionCount; Failures: $script:failureCount"
if ($script:failureCount -gt 0) {
    exit 1
}
exit 0
