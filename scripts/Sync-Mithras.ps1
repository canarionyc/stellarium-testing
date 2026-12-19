<#
.SYNOPSIS
    Sync plain project files between the local Mithras Git folder and Google Drive.

.DESCRIPTION
    Keeps Google Drive virtual files (such as .gdoc, .gsheet, and extensionless
    Google Earth stubs) out of version control by only copying real files that
    match the -Include wildcard allowlist. Never copies or creates .git metadata
    inside Google Drive.

.PARAMETER RemoteDir
    Directory inside Google Drive. Can be a path relative to -DriveRoot
    (for example "Mithras" or "Studies\Mithras") or a full rooted path.

.PARAMETER DriveRoot
    Base path of the mounted Google Drive folder. Defaults to "H:\My Drive".

.PARAMETER Direction
    Push: Local Git -> Google Drive (default)
    Pull: Google Drive -> Local Git
    Both: Copy whichever side has the newer LastWriteTimeUtc (no deletes)

.PARAMETER LocalDir
    Local version-controlled Mithras directory. Defaults to <repo>\Mithras.

.PARAMETER Include
    Wildcard patterns of real files eligible for sync.

.PARAMETER AlsoStellariumScripts
    When set, also sync *.ssc files from -LocalDir into %APPDATA%\Stellarium\scripts.

.PARAMETER DryRun
    Preview copy/update actions without writing any files.
#>
[CmdletBinding()]
param(
    [string]$RemoteDir = "Mithras",
    [string]$DriveRoot = "H:\My Drive",
    [ValidateSet("Push", "Pull", "Both")]
    [string]$Direction = "Push",
    [string]$LocalDir = "",
    [string[]]$Include = @("*.ssc", "*.kml", "*.svg", "*.ini", "*.obj", "*.mtl", "*.md", "*.txt"),
    [switch]$AlsoStellariumScripts,
    [switch]$DryRun
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

# Default LocalDir after param binding so $PSScriptRoot is populated in PS 5.1
if ([string]::IsNullOrWhiteSpace($LocalDir)) {
    $scriptDir = if ($PSScriptRoot) { $PSScriptRoot } else { Split-Path -Parent $MyInvocation.MyCommand.Path }
    $LocalDir = Join-Path (Split-Path -Parent $scriptDir) "Mithras"
}

# Resolve remote path (supports relative path under DriveRoot or full path)
if ([System.IO.Path]::IsPathRooted($RemoteDir)) {
    $RemotePath = $RemoteDir
} else {
    $RemotePath = Join-Path $DriveRoot $RemoteDir
}

# Normalize trailing separators for clean relative path slicing
$LocalDir = [System.IO.Path]::GetFullPath($LocalDir).TrimEnd('\')
$RemotePath = [System.IO.Path]::GetFullPath($RemotePath).TrimEnd('\')

$script:Copied = 0
$script:Updated = 0
$script:Skipped = 0
$script:Warnings = 0

function Test-MatchesInclude {
    param(
        [string]$FileName,
        [string[]]$Patterns
    )
    foreach ($pattern in $Patterns) {
        if ($FileName -like $pattern) {
            return $true
        }
    }
    return $false
}

function Get-RelativeFileMap {
    param(
        [string]$RootDir,
        [string[]]$Patterns
    )
    $map = @{}
    if (-not (Test-Path -LiteralPath $RootDir -PathType Container)) {
        return $map
    }
    $prefixLen = $RootDir.Length + 1
    $items = Get-ChildItem -LiteralPath $RootDir -File -Recurse -ErrorAction Stop
    foreach ($item in $items) {
        $relPath = $item.FullName.Substring($prefixLen)
        # Exclude any .git directory contents defensively
        if ($relPath -match '(^|\\)\.git(\\|$)') {
            continue
        }
        if (Test-MatchesInclude -FileName $item.Name -Patterns $Patterns) {
            $map[$relPath] = $item
        }
    }
    return $map
}

function Copy-TrackedFile {
    param(
        [System.IO.FileInfo]$SourceFile,
        [string]$DestPath,
        [string]$Label,
        [bool]$IsUpdate
    )
    $destParent = Split-Path -Parent $DestPath
    $verb = if ($IsUpdate) { "UPDATE" } else { "COPY" }
    if ($DryRun) {
        Write-Host "[$verb] (dry-run) $Label"
    } else {
        if (-not (Test-Path -LiteralPath $destParent -PathType Container)) {
            $null = New-Item -ItemType Directory -Path $destParent -Force
        }
        Copy-Item -LiteralPath $SourceFile.FullName -Destination $DestPath -Force
        Write-Host "[$verb] $Label"
    }
    if ($IsUpdate) {
        $script:Updated++
    } else {
        $script:Copied++
    }
}

function Sync-OneWay {
    param(
        [string]$SourceRoot,
        [string]$DestRoot,
        [string]$DirectionTag,
        [string[]]$Patterns
    )
    $srcMap = Get-RelativeFileMap -RootDir $SourceRoot -Patterns $Patterns
    foreach ($rel in ($srcMap.Keys | Sort-Object)) {
        $srcFile = $srcMap[$rel]
        $destFile = Join-Path $DestRoot $rel
        $label = "$DirectionTag : $rel"
        try {
            if (-not (Test-Path -LiteralPath $destFile -PathType Leaf)) {
                Copy-TrackedFile -SourceFile $srcFile -DestPath $destFile -Label $label -IsUpdate $false
                continue
            }
            $srcHash = (Get-FileHash -LiteralPath $srcFile.FullName -Algorithm SHA256).Hash
            $dstHash = (Get-FileHash -LiteralPath $destFile -Algorithm SHA256).Hash
            if ($srcHash -eq $dstHash) {
                Write-Host "[SKIP] $label (unchanged)"
                $script:Skipped++
            } else {
                Copy-TrackedFile -SourceFile $srcFile -DestPath $destFile -Label $label -IsUpdate $true
            }
        } catch {
            Write-Warning "[WARN] Failed to process $label : $($_.Exception.Message)"
            $script:Warnings++
        }
    }
}

# Ensure LocalDir exists
if (-not (Test-Path -LiteralPath $LocalDir -PathType Container)) {
    if ($DryRun) {
        Write-Host "[INFO] (dry-run) Would create local directory: $LocalDir"
    } else {
        $null = New-Item -ItemType Directory -Path $LocalDir -Force
        Write-Host "[INFO] Created local directory: $LocalDir"
    }
}

# Validate / prepare RemotePath
if (-not (Test-Path -LiteralPath $RemotePath -PathType Container)) {
    if ($Direction -eq "Push") {
        if (-not [System.IO.Path]::IsPathRooted($RemoteDir) -and -not (Test-Path -LiteralPath $DriveRoot -PathType Container)) {
            throw "DriveRoot does not exist or is not mounted: $DriveRoot"
        }
        if ($DryRun) {
            Write-Host "[INFO] (dry-run) Would create remote directory: $RemotePath"
        } else {
            $null = New-Item -ItemType Directory -Path $RemotePath -Force
            Write-Host "[INFO] Created remote directory: $RemotePath"
        }
    } else {
        throw "Remote directory does not exist: $RemotePath"
    }
}

Write-Host "[INFO] Direction : $Direction"
Write-Host "[INFO] LocalDir  : $LocalDir"
Write-Host "[INFO] RemotePath: $RemotePath"
Write-Host "[INFO] Include   : $($Include -join ', ')"
if ($DryRun) {
    Write-Host "[INFO] Mode      : DryRun (no files will be modified)"
}

if ($Direction -eq "Push") {
    Sync-OneWay -SourceRoot $LocalDir -DestRoot $RemotePath -DirectionTag "Local->Drive" -Patterns $Include
} elseif ($Direction -eq "Pull") {
    Sync-OneWay -SourceRoot $RemotePath -DestRoot $LocalDir -DirectionTag "Drive->Local" -Patterns $Include
} else {
    # Both: union of relative paths, copying newer file when contents differ (no deletes)
    $localMap = Get-RelativeFileMap -RootDir $LocalDir -Patterns $Include
    $remoteMap = Get-RelativeFileMap -RootDir $RemotePath -Patterns $Include
    $allKeys = @{}
    foreach ($k in $localMap.Keys) { $allKeys[$k] = $true }
    foreach ($k in $remoteMap.Keys) { $allKeys[$k] = $true }

    foreach ($rel in ($allKeys.Keys | Sort-Object)) {
        $hasLocal = $localMap.ContainsKey($rel)
        $hasRemote = $remoteMap.ContainsKey($rel)
        try {
            if ($hasLocal -and -not $hasRemote) {
                Copy-TrackedFile -SourceFile $localMap[$rel] -DestPath (Join-Path $RemotePath $rel) -Label "Local->Drive : $rel" -IsUpdate $false
            } elseif ($hasRemote -and -not $hasLocal) {
                Copy-TrackedFile -SourceFile $remoteMap[$rel] -DestPath (Join-Path $LocalDir $rel) -Label "Drive->Local : $rel" -IsUpdate $false
            } else {
                $lFile = $localMap[$rel]
                $rFile = $remoteMap[$rel]
                $lHash = (Get-FileHash -LiteralPath $lFile.FullName -Algorithm SHA256).Hash
                $rHash = (Get-FileHash -LiteralPath $rFile.FullName -Algorithm SHA256).Hash
                if ($lHash -eq $rHash) {
                    Write-Host "[SKIP] Both : $rel (unchanged)"
                    $script:Skipped++
                } elseif ($lFile.LastWriteTimeUtc -gt $rFile.LastWriteTimeUtc) {
                    Copy-TrackedFile -SourceFile $lFile -DestPath $rFile.FullName -Label "Local->Drive (newer) : $rel" -IsUpdate $true
                } else {
                    Copy-TrackedFile -SourceFile $rFile -DestPath $lFile.FullName -Label "Drive->Local (newer) : $rel" -IsUpdate $true
                }
            }
        } catch {
            Write-Warning "[WARN] Failed to process Both : $rel : $($_.Exception.Message)"
            $script:Warnings++
        }
    }
}

# Optionally deploy *.ssc files to Stellarium's user scripts directory
if ($AlsoStellariumScripts) {
    $stellariumScriptsDir = Join-Path $env:APPDATA "Stellarium\scripts"
    Write-Host "[INFO] Stellarium scripts dir: $stellariumScriptsDir"
    if (-not (Test-Path -LiteralPath $stellariumScriptsDir -PathType Container)) {
        if ($DryRun) {
            Write-Host "[INFO] (dry-run) Would create Stellarium scripts directory: $stellariumScriptsDir"
        } else {
            $null = New-Item -ItemType Directory -Path $stellariumScriptsDir -Force
            Write-Host "[INFO] Created Stellarium scripts directory: $stellariumScriptsDir"
        }
    }
    Sync-OneWay -SourceRoot $LocalDir -DestRoot $stellariumScriptsDir -DirectionTag "Local->Stellarium" -Patterns @("*.ssc")
}

Write-Host "[SUMMARY] Copied=$($script:Copied) Updated=$($script:Updated) Skipped=$($script:Skipped) Warnings=$($script:Warnings)"
