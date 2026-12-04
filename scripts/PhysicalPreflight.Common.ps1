# TUNTAS physical preflight shared helpers.
#
# This file contains only deterministic helpers used by the physical preflight
# runner and its script-level tests. It never invokes ADB. The helpers keep the
# approved evidence root, redaction, inventory parsing, identity validation, and
# process capture in one place so both the runner and tests use the same rules.

Set-StrictMode -Version Latest

$script:ApprovedEvidenceRelativePath = "docs\reports\evidence\phase_02d_5a_8"
$script:ApprovedEvidenceDirectoryName = "phase_02d_5a_8"
$script:DeviceAlias = "DEVICE-01"
$script:ExpectedManufacturer = "TECNO"
$script:ExpectedModel = "KM7"
$script:ExpectedAndroidRelease = "15"
$script:ExpectedApiLevel = "35"
$script:ExpectedBootCompleted = "1"

function Get-PreflightFullPath {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path
    )

    if ([string]::IsNullOrWhiteSpace($Path)) {
        throw "A path is required."
    }
    try {
        return [IO.Path]::GetFullPath($Path)
    } catch {
        throw "The supplied path is not a valid absolute path."
    }
}

function Get-PreflightPathWithoutTrailingSeparator {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path
    )

    $full = Get-PreflightFullPath -Path $Path
    return $full.TrimEnd(
        [IO.Path]::DirectorySeparatorChar,
        [IO.Path]::AltDirectorySeparatorChar
    )
}

function Test-PreflightPathWithinRoot {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path,
        [Parameter(Mandatory = $true)]
        [string]$Root,
        [switch]$AllowRoot
    )

    $fullPath = Get-PreflightPathWithoutTrailingSeparator -Path $Path
    $fullRoot = Get-PreflightPathWithoutTrailingSeparator -Path $Root
    if ([string]::Equals($fullPath, $fullRoot, [StringComparison]::OrdinalIgnoreCase)) {
        return $AllowRoot.IsPresent
    }
    $prefix = $fullRoot + [IO.Path]::DirectorySeparatorChar
    return $fullPath.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase)
}

function Assert-PreflightPathWithinRoot {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path,
        [Parameter(Mandatory = $true)]
        [string]$Root,
        [string]$Label = "Path",
        [switch]$AllowRoot
    )

    if (-not (Test-PreflightPathWithinRoot -Path $Path -Root $Root -AllowRoot:$AllowRoot)) {
        throw "$Label is outside the approved evidence root."
    }
}

function Get-PreflightEvidenceRoot {
    param(
        [Parameter(Mandatory = $true)]
        [string]$RepositoryRoot
    )

    $repositoryFull = Get-PreflightPathWithoutTrailingSeparator -Path $RepositoryRoot
    $expectedRoot = Get-PreflightFullPath -Path (
        Join-Path $repositoryFull $script:ApprovedEvidenceRelativePath
    )
    Assert-PreflightPathWithinRoot -Path $expectedRoot -Root $repositoryFull `
        -Label "Evidence root"

    $prefix = $repositoryFull + [IO.Path]::DirectorySeparatorChar
    if (-not $expectedRoot.StartsWith($prefix, [StringComparison]::OrdinalIgnoreCase)) {
        throw "Evidence root is outside the repository."
    }
    $relative = $expectedRoot.Substring($prefix.Length)
    if (-not [string]::Equals(
            $relative,
            $script:ApprovedEvidenceRelativePath,
            [StringComparison]::OrdinalIgnoreCase)) {
        throw "Evidence root does not match the approved phase directory."
    }
    return $expectedRoot
}

function Resolve-PreflightEvidencePath {
    param(
        [Parameter(Mandatory = $true)]
        [string]$RepositoryRoot,
        [Parameter(Mandatory = $true)]
        [string]$RelativePath
    )

    if ([string]::IsNullOrWhiteSpace($RelativePath)) {
        throw "An evidence-relative path is required."
    }
    if ([IO.Path]::IsPathRooted($RelativePath)) {
        throw "Evidence paths must be relative to the approved root."
    }
    if ($RelativePath -match ":" -or
        $RelativePath -match "(^|[\\/])\.\.([\\/]|$)") {
        throw "Evidence paths may not contain traversal or drive qualifiers."
    }

    $root = Get-PreflightEvidenceRoot -RepositoryRoot $RepositoryRoot
    $candidate = Get-PreflightFullPath -Path (Join-Path $root $RelativePath)
    Assert-PreflightPathWithinRoot -Path $candidate -Root $root -Label "Evidence path"
    return $candidate
}

function New-PreflightAttemptId {
    return [DateTime]::UtcNow.ToString(
        "yyyyMMddTHHmmssfffZ",
        [Globalization.CultureInfo]::InvariantCulture
    )
}

function Initialize-PreflightEvidenceDirectory {
    param(
        [Parameter(Mandatory = $true)]
        [string]$RepositoryRoot,
        [string]$AttemptId = (New-PreflightAttemptId)
    )

    $root = Get-PreflightEvidenceRoot -RepositoryRoot $RepositoryRoot
    if ($AttemptId -notmatch "^\d{8}T\d{9}Z$") {
        throw "The evidence attempt directory must use the UTC timestamp identifier."
    }
    $attemptDirectory = Resolve-PreflightEvidencePath -RepositoryRoot $RepositoryRoot `
        -RelativePath $AttemptId
    $actualParent = Get-PreflightPathWithoutTrailingSeparator -Path (
        Split-Path -Parent $attemptDirectory
    )
    if (-not [string]::Equals(
            $actualParent,
            $root,
            [StringComparison]::OrdinalIgnoreCase)) {
        throw "The evidence attempt directory must be a direct child of the approved root."
    }
    if (Test-Path -LiteralPath $attemptDirectory) {
        throw "The evidence attempt directory already exists; refusing to reuse it."
    }

    if (-not (Test-Path -LiteralPath $root -PathType Container)) {
        New-Item -ItemType Directory -Path $root -Force -ErrorAction Stop | Out-Null
    }
    New-Item -ItemType Directory -Path $attemptDirectory -ErrorAction Stop | Out-Null

    return [pscustomobject]@{
        EvidenceRoot = $root
        AttemptId = $AttemptId
        OutputDirectory = $attemptDirectory
        EventLogPath = (Join-Path $attemptDirectory "events.jsonl")
        DeviceAlias = $script:DeviceAlias
    }
}

function New-PreflightRedactionMap {
    param(
        [string[]]$SensitiveValues = @()
    )

    $map = [ordered]@{}
    $index = 0
    foreach ($value in @($SensitiveValues)) {
        if ([string]::IsNullOrWhiteSpace($value)) {
            continue
        }
        $alreadyMapped = $false
        foreach ($existing in $map.Keys) {
            if ([string]::Equals($existing, $value, [StringComparison]::Ordinal)) {
                $alreadyMapped = $true
                break
            }
        }
        if (-not $alreadyMapped) {
            $index++
            $map[$value] = ("DEVICE-{0:D2}" -f $index)
        }
    }
    return $map
}

function Protect-PreflightText {
    param(
        [AllowNull()]
        [string]$Text,
        [string[]]$SensitiveValues = @(),
        [hashtable]$ReplacementMap = $null
    )

    if ($null -eq $Text) {
        return $null
    }
    if ($null -eq $ReplacementMap) {
        $ReplacementMap = New-PreflightRedactionMap -SensitiveValues $SensitiveValues
    }
    $result = $Text
    foreach ($key in $ReplacementMap.Keys) {
        $result = [regex]::Replace(
            $result,
            [regex]::Escape([string]$key),
            [string]$ReplacementMap[$key],
            [Text.RegularExpressions.RegexOptions]::IgnoreCase
        )
    }
    return $result
}

function Get-PreflightSafeErrorMessage {
    param(
        [AllowNull()]
        [string]$Message,
        [string[]]$SensitiveValues = @()
    )

    if ([string]::IsNullOrWhiteSpace($Message)) {
        return "The physical preflight failed."
    }
    return Protect-PreflightText -Text $Message -SensitiveValues $SensitiveValues
}

function Format-PreflightCommandLine {
    param(
        [string[]]$Arguments = @(),
        [string[]]$SensitiveValues = @()
    )

    $argumentLine = [string]::Join(" ", @($Arguments))
    return Protect-PreflightText -Text $argumentLine -SensitiveValues $SensitiveValues
}

function Write-PreflightTextEvidence {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path,
        [AllowNull()]
        [string]$Text,
        [Parameter(Mandatory = $true)]
        [string]$EvidenceDirectory,
        [Parameter(Mandatory = $true)]
        [string]$EvidenceRoot,
        [string[]]$SensitiveValues = @()
    )

    Assert-PreflightPathWithinRoot -Path $Path -Root $EvidenceDirectory `
        -Label "Evidence file"
    Assert-PreflightPathWithinRoot -Path $Path -Root $EvidenceRoot `
        -Label "Evidence file"
    $safeText = Protect-PreflightText -Text $Text -SensitiveValues $SensitiveValues
    Set-Content -LiteralPath $Path -Value $safeText -Encoding UTF8
}

function Write-PreflightJsonEvidence {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path,
        [AllowNull()]
        $InputObject,
        [Parameter(Mandatory = $true)]
        [string]$EvidenceDirectory,
        [Parameter(Mandatory = $true)]
        [string]$EvidenceRoot,
        [string[]]$SensitiveValues = @()
    )

    Assert-PreflightPathWithinRoot -Path $Path -Root $EvidenceDirectory `
        -Label "Evidence file"
    Assert-PreflightPathWithinRoot -Path $Path -Root $EvidenceRoot `
        -Label "Evidence file"
    $json = $InputObject | ConvertTo-Json -Depth 10
    $safeJson = Protect-PreflightText -Text $json -SensitiveValues $SensitiveValues
    Set-Content -LiteralPath $Path -Value $safeJson -Encoding UTF8
}

function Write-PreflightEvent {
    param(
        [Parameter(Mandatory = $true)]
        [string]$EventLogPath,
        [Parameter(Mandatory = $true)]
        [string]$EvidenceDirectory,
        [Parameter(Mandatory = $true)]
        [string]$EvidenceRoot,
        [Parameter(Mandatory = $true)]
        [string]$Event,
        [Parameter(Mandatory = $true)]
        [string]$Name,
        [hashtable]$Data = @{},
        [string[]]$SensitiveValues = @()
    )

    Assert-PreflightPathWithinRoot -Path $EventLogPath -Root $EvidenceDirectory `
        -Label "Event log"
    Assert-PreflightPathWithinRoot -Path $EventLogPath -Root $EvidenceRoot `
        -Label "Event log"

    $record = [ordered]@{
        hostUtc = [DateTime]::UtcNow.ToString("o")
        event = $Event
        name = $Name
    }
    foreach ($key in $Data.Keys) {
        $record[$key] = $Data[$key]
    }
    $json = $record | ConvertTo-Json -Compress -Depth 10
    $safeJson = Protect-PreflightText -Text $json -SensitiveValues $SensitiveValues
    Add-Content -LiteralPath $EventLogPath -Value $safeJson -Encoding UTF8
}

function Save-PreflightProcessEvidence {
    param(
        [Parameter(Mandatory = $true)]
        $Result,
        [Parameter(Mandatory = $true)]
        [string]$Prefix,
        [Parameter(Mandatory = $true)]
        [string]$EvidenceDirectory,
        [Parameter(Mandatory = $true)]
        [string]$EvidenceRoot,
        [string[]]$SensitiveValues = @()
    )

    $safePrefix = $Prefix -replace "[^A-Za-z0-9_-]", "_"
    $stdoutPath = Join-Path $EvidenceDirectory "$safePrefix-stdout.txt"
    $stderrPath = Join-Path $EvidenceDirectory "$safePrefix-stderr.txt"
    Write-PreflightTextEvidence -Path $stdoutPath -Text $Result.Stdout `
        -EvidenceDirectory $EvidenceDirectory -EvidenceRoot $EvidenceRoot `
        -SensitiveValues $SensitiveValues
    Write-PreflightTextEvidence -Path $stderrPath -Text $Result.Stderr `
        -EvidenceDirectory $EvidenceDirectory -EvidenceRoot $EvidenceRoot `
        -SensitiveValues $SensitiveValues
    return [pscustomobject]@{
        StdoutPath = $stdoutPath
        StderrPath = $stderrPath
        StdoutFile = [IO.Path]::GetFileName($stdoutPath)
        StderrFile = [IO.Path]::GetFileName($stderrPath)
    }
}

function Test-PreflightRejectedSerialPattern {
    param(
        [AllowNull()]
        [string]$Serial
    )

    if ([string]::IsNullOrWhiteSpace($Serial)) {
        return $true
    }
    if (-not [string]::Equals($Serial, $Serial.Trim(), [StringComparison]::Ordinal)) {
        return $true
    }
    return ($Serial -match "(?i)^emulator-|:|_adb-tls-|\.tcp$")
}

function Read-AdbDeviceInventory {
    param(
        [AllowNull()]
        [string]$Stdout,
        [AllowNull()]
        [string]$AuthorizedSerial
    )

    $baseResult = [ordered]@{
        Accepted = $false
        ReasonCode = "UNKNOWN"
        Reason = "The ADB inventory could not be interpreted."
        ListedDeviceCount = 0
        ExactlyOneDevice = $false
        ExactlyOneAuthorizedDevice = $false
        DeviceAlias = $script:DeviceAlias
        State = $null
        Transport = "unknown"
        TransportId = $null
        UsbTransportVerified = $false
        DiscoveredSerial = $null
    }

    if ([string]::IsNullOrWhiteSpace($Stdout)) {
        $baseResult.ReasonCode = "EMPTY_INVENTORY"
        $baseResult.Reason = "The ADB inventory was empty."
        return [pscustomobject]$baseResult
    }

    $rows = @(
        $Stdout -split "\r?\n" |
            ForEach-Object { $_.TrimEnd() } |
            Where-Object {
                $_.Trim() -ne "" -and
                $_ -notmatch "^\s*List of devices attached\s*$" -and
                $_ -notmatch "^\s*\*"
            }
    )

    $baseResult.ListedDeviceCount = $rows.Count
    if ($rows.Count -eq 0) {
        $baseResult.ReasonCode = "NO_DEVICE"
        $baseResult.Reason = "No ADB device was listed."
        return [pscustomobject]$baseResult
    }
    if ($rows.Count -ne 1) {
        $baseResult.ReasonCode = "DEVICE_COUNT"
        $baseResult.Reason = "The ADB inventory did not list exactly one device."
        return [pscustomobject]$baseResult
    }

    $baseResult.ExactlyOneDevice = $true
    $fields = @($rows[0].Trim() -split "\s+")
    if ($fields.Count -lt 2) {
        $baseResult.ReasonCode = "MALFORMED_ROW"
        $baseResult.Reason = "The ADB inventory row was malformed."
        return [pscustomobject]$baseResult
    }

    $listedSerial = $fields[0]
    $state = $fields[1]
    $baseResult.State = $state
    if (-not [string]::Equals($state, "device", [StringComparison]::Ordinal)) {
        $baseResult.ReasonCode = if ([string]::Equals($state, "unauthorized", [StringComparison]::Ordinal)) {
            "UNAUTHORIZED_DEVICE"
        } else {
            "DEVICE_STATE"
        }
        $baseResult.Reason = "The only listed device is not in the authorized online state."
        return [pscustomobject]$baseResult
    }
    if (Test-PreflightRejectedSerialPattern -Serial $listedSerial) {
        $baseResult.ReasonCode = "EMULATOR_OR_WIRELESS"
        $baseResult.Reason = "The listed device is an emulator or a wireless ADB target."
        return [pscustomobject]$baseResult
    }
    if (-not [string]::IsNullOrWhiteSpace($AuthorizedSerial) -and
        -not [string]::Equals($listedSerial, $AuthorizedSerial, [StringComparison]::Ordinal)) {
        $baseResult.ReasonCode = "UNAUTHORIZED_DEVICE"
        $baseResult.Reason = "The only listed device does not match the authorized serial."
        return [pscustomobject]$baseResult
    }

    if ($rows[0] -notmatch "(?:^|\s)(usb:[^\s]+)") {
        $baseResult.ReasonCode = "TRANSPORT_NOT_USB"
        $baseResult.Reason = "ADB did not identify the selected connection as USB."
        return [pscustomobject]$baseResult
    }

    $baseResult.Accepted = $true
    $baseResult.ReasonCode = "ACCEPTED"
    $baseResult.Reason = "Exactly one authorized USB device was accepted."
    $baseResult.ExactlyOneAuthorizedDevice = $true
    $baseResult.Transport = "usb"
    $baseResult.TransportId = $Matches[1]
    $baseResult.UsbTransportVerified = $true
    $baseResult.DiscoveredSerial = $listedSerial
    return [pscustomobject]$baseResult
}

function ConvertTo-NormalizedDeviceProperty {
    param(
        [AllowNull()]
        [string]$Value
    )

    if ($null -eq $Value) {
        return ""
    }
    return (($Value.Trim() -replace "\s+", " ").ToUpperInvariant())
}

function Test-PhysicalDeviceIdentity {
    param(
        [AllowNull()]
        [string]$Manufacturer,
        [AllowNull()]
        [string]$Model,
        [AllowNull()]
        [string]$AndroidRelease,
        [AllowNull()]
        [string]$ApiLevel,
        [AllowNull()]
        [string]$BootCompleted
    )

    $normalizedManufacturer = ConvertTo-NormalizedDeviceProperty -Value $Manufacturer
    $normalizedModel = ConvertTo-NormalizedDeviceProperty -Value $Model
    $normalizedRelease = ConvertTo-NormalizedDeviceProperty -Value $AndroidRelease
    $normalizedApiLevel = ConvertTo-NormalizedDeviceProperty -Value $ApiLevel
    $normalizedBoot = ConvertTo-NormalizedDeviceProperty -Value $BootCompleted
    $reasons = New-Object System.Collections.Generic.List[string]

    if (-not [string]::Equals(
            $normalizedManufacturer,
            $script:ExpectedManufacturer,
            [StringComparison]::Ordinal)) {
        $reasons.Add("MANUFACTURER")
    }
    if (-not ([string]::Equals(
                $normalizedModel,
                $script:ExpectedModel,
                [StringComparison]::Ordinal) -or
            [string]::Equals(
                $normalizedModel,
                "TECNO KM7",
                [StringComparison]::Ordinal))) {
        $reasons.Add("MODEL")
    }
    if (-not [string]::Equals(
            $normalizedRelease,
            $script:ExpectedAndroidRelease,
            [StringComparison]::Ordinal)) {
        $reasons.Add("ANDROID_RELEASE")
    }
    if (-not [string]::Equals(
            $normalizedApiLevel,
            $script:ExpectedApiLevel,
            [StringComparison]::Ordinal)) {
        $reasons.Add("API_LEVEL")
    }
    if (-not [string]::Equals(
            $normalizedBoot,
            $script:ExpectedBootCompleted,
            [StringComparison]::Ordinal)) {
        $reasons.Add("BOOT_COMPLETED")
    }

    return [pscustomobject]@{
        Accepted = ($reasons.Count -eq 0)
        Reasons = [string[]]$reasons.ToArray()
        Manufacturer = $normalizedManufacturer
        Model = $normalizedModel
        AndroidRelease = $normalizedRelease
        ApiLevel = $normalizedApiLevel
        BootCompleted = $normalizedBoot
        ExpectedManufacturer = $script:ExpectedManufacturer
        ExpectedModel = $script:ExpectedModel
        ExpectedAndroidRelease = $script:ExpectedAndroidRelease
        ExpectedApiLevel = $script:ExpectedApiLevel
        ExpectedBootCompleted = $script:ExpectedBootCompleted
    }
}

function Invoke-PreflightProcessCapture {
    param(
        [Parameter(Mandatory = $true)]
        [string]$Name,
        [Parameter(Mandatory = $true)]
        [string]$FilePath,
        [string[]]$Arguments = @(),
        [int]$TimeoutSeconds = 120
    )

    $argumentLine = [string]::Join(" ", @($Arguments))
    $startFilePath = $FilePath
    $startArguments = $argumentLine
    if ([IO.Path]::GetExtension($FilePath) -match "^\.(bat|cmd)$") {
        $command = '"' + $FilePath + '" ' + $argumentLine
        $startFilePath = $env:ComSpec
        $startArguments = '/d /s /c "' + $command + '"'
    }

    $startInfo = New-Object System.Diagnostics.ProcessStartInfo
    $startInfo.FileName = $startFilePath
    $startInfo.Arguments = $startArguments
    $startInfo.UseShellExecute = $false
    $startInfo.RedirectStandardOutput = $true
    $startInfo.RedirectStandardError = $true
    $startInfo.CreateNoWindow = $true

    $process = New-Object System.Diagnostics.Process
    $process.StartInfo = $startInfo
    $startedUtc = [DateTime]::UtcNow
    try {
        if (-not $process.Start()) {
            throw "Process start returned false."
        }
    } catch {
        throw "Could not start $Name."
    }

    $stdoutTask = $process.StandardOutput.ReadToEndAsync()
    $stderrTask = $process.StandardError.ReadToEndAsync()
    $timedOut = $false
    if (-not $process.WaitForExit($TimeoutSeconds * 1000)) {
        $timedOut = $true
        try {
            $process.Kill()
        } catch {
        }
        try {
            $process.WaitForExit(5000) | Out-Null
        } catch {
        }
    }

    try {
        $stdout = $stdoutTask.GetAwaiter().GetResult()
        $stderr = $stderrTask.GetAwaiter().GetResult()
    } catch {
        throw "Could not capture $Name output."
    }

    $exitCode = -1
    try {
        $exitCode = $process.ExitCode
    } catch {
    }
    $finishedUtc = [DateTime]::UtcNow
    $process.Dispose()

    return [pscustomobject]@{
        Name = $Name
        ExitCode = $exitCode
        TimedOut = $timedOut
        Stdout = $stdout
        Stderr = $stderr
        StartedUtc = $startedUtc
        FinishedUtc = $finishedUtc
    }
}
