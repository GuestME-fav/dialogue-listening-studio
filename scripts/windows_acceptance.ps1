[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [string] $EvidenceDirectory,

    [Parameter(Mandatory, ParameterSetName = 'Initialize')]
    [string] $InstallerPath,

    [Parameter(Mandatory, ParameterSetName = 'Snapshot')]
    [string] $WavPath,

    [Parameter(Mandatory, ParameterSetName = 'Snapshot')]
    [string] $Mp3Path,

    [Parameter(Mandatory, ParameterSetName = 'Compare')]
    [ValidateSet('Offline', 'Uninstalled')]
    [string] $After
)

$ErrorActionPreference = 'Stop'
$evidence = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($EvidenceDirectory)
$cache = Join-Path $evidence 'hub'
$preflight = Join-Path $evidence 'preflight.json'
$baseline = Join-Path $evidence 'online.json'
$installerHash = 'edabedf803acf46718e61280673e1304533b73bac5e5c77ba885a0964472e5d6'

function Get-FileEvidence([string] $Label, [string] $Path) {
    $file = Get-Item -LiteralPath $Path
    if ($file.PSIsContainer -or $file.Length -eq 0) {
        throw "Expected a non-empty file for ${Label}: $Path"
    }
    [ordered]@{
        label = $Label
        path = $file.FullName
        bytes = $file.Length
        sha256 = (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
    }
}

function Write-Evidence([string] $Path, [System.Collections.IDictionary] $Data) {
    $temporaryPath = Join-Path $evidence ([guid]::NewGuid().ToString('N') + '.tmp')
    try {
        [IO.File]::WriteAllText($temporaryPath, (ConvertTo-Json -InputObject $Data -Depth 5))
        # A completed stage must never overwrite evidence from an earlier run.
        [IO.File]::Move($temporaryPath, $Path)
    }
    finally {
        [IO.File]::Delete($temporaryPath)
    }
}

switch ($PSCmdlet.ParameterSetName) {
    'Initialize' {
        $installer = Get-FileEvidence 'Windows 0.1.5 installer' $InstallerPath
        if ($installer.sha256 -ne $installerHash) {
            throw "Installer SHA-256 does not match Windows 0.1.5: $($installer.sha256)"
        }
        if (Test-Path -LiteralPath $evidence) {
            throw "Choose a new evidence directory: $evidence"
        }
        [IO.Directory]::CreateDirectory($cache) | Out-Null
        if (Get-ChildItem -LiteralPath $cache -Force | Select-Object -First 1) {
            throw "The run must begin with an empty Hub cache: $cache"
        }
        Write-Evidence $preflight ([ordered]@{
            utc = [DateTime]::UtcNow.ToString('o')
            windows = [Environment]::OSVersion.VersionString
            installer = $installer
            empty_hub_cache = $cache
        })
        Write-Output "Verified installer. Use this empty directory as HF_HUB_CACHE: $cache"
    }
    'Snapshot' {
        $started = Get-Content -LiteralPath $preflight -Raw -Encoding UTF8 | ConvertFrom-Json
        if ($started.installer.sha256 -ne $installerHash -or $started.empty_hub_cache -ne $cache) {
            throw 'The preflight report does not match this run.'
        }
        if ([IO.Path]::GetExtension($WavPath) -ne '.wav' -or [IO.Path]::GetExtension($Mp3Path) -ne '.mp3') {
            throw 'Choose one .wav and one .mp3 file from the online run.'
        }
        $model = Join-Path $cache 'models--hexgrad--Kokoro-82M'
        $ref = Join-Path $model 'refs/main'
        $revision = (Get-Content -LiteralPath $ref -Raw -Encoding UTF8).Trim()
        if ($revision -notmatch '^[0-9a-f]{40}$') {
            throw 'The Kokoro cache has an invalid refs/main revision.'
        }
        $snapshot = Join-Path $model "snapshots/$revision"
        $files = @(
            Get-FileEvidence 'revision' $ref
            Get-FileEvidence 'config' (Join-Path $snapshot 'config.json')
            Get-FileEvidence 'model' (Join-Path $snapshot 'kokoro-v1_0.pth')
            Get-FileEvidence 'Heart' (Join-Path $snapshot 'voices/af_heart.pt')
            Get-FileEvidence 'Bella' (Join-Path $snapshot 'voices/af_bella.pt')
            Get-FileEvidence 'WAV export' $WavPath
            Get-FileEvidence 'MP3 export' $Mp3Path
        )
        Write-Evidence $baseline ([ordered]@{
            utc = [DateTime]::UtcNow.ToString('o')
            revision = $revision
            files = $files
        })
        Write-Output "Recorded $($files.Count) files in $baseline"
    }
    'Compare' {
        $online = Get-Content -LiteralPath $baseline -Raw -Encoding UTF8 | ConvertFrom-Json
        if ($online.files.Count -ne 7) {
            throw 'The online report must contain all seven file hashes.'
        }
        $different = @(
            foreach ($previous in $online.files) {
                $file = Get-Item -LiteralPath $previous.path -ErrorAction SilentlyContinue
                if ($null -eq $file -or $file.PSIsContainer) {
                    "Missing $($previous.label): $($previous.path)"
                }
                elseif ($file.Length -ne $previous.bytes -or
                        (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash -ne $previous.sha256) {
                    "Changed $($previous.label): $($previous.path)"
                }
            }
        )
        if ($different.Count -gt 0) {
            throw ($different -join [Environment]::NewLine)
        }
        $report = Join-Path $evidence ($After.ToLowerInvariant() + '.json')
        Write-Evidence $report ([ordered]@{
            utc = [DateTime]::UtcNow.ToString('o')
            after = $After
            baseline_sha256 = (Get-FileHash -LiteralPath $baseline -Algorithm SHA256).Hash.ToLowerInvariant()
            matched_files = $online.files.Count
        })
        Write-Output "Matched all $($online.files.Count) files. Report: $report"
    }
}
