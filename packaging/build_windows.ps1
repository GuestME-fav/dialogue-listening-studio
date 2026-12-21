[CmdletBinding()]
param(
    [string]$Python,
    [string]$InnoSetupCompiler,
    [string]$BuildRoot,
    [string]$ReleaseRoot,
    [switch]$PortableOnly,
    [string]$EspeakPayload,
    [string]$ModelWheel
)

$ErrorActionPreference = 'Stop'

function Invoke-Checked([string]$Executable, [string[]]$Arguments) {
    & $Executable @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "$Executable failed (exit $LASTEXITCODE): $($Arguments -join ' ')"
    }
}

$root = Split-Path $PSScriptRoot -Parent
$previousPyInstallerCache = $env:PYINSTALLER_CONFIG_DIR
$previousEspeakPayload = $env:KLS_WINDOWS_ESPEAK_PAYLOAD
Push-Location $root
try {
    $pythonArgs = @()
    if (!$Python) {
        $Python = 'py'
        $pythonArgs = @('-3.11')
    }
    Invoke-Checked $Python ($pythonArgs + @(
        '-c', "import platform, sys; sys.exit(0 if sys.version_info[:2] == (3, 11) and sys.platform == 'win32' and sys.maxsize > 2**32 and platform.machine().upper() in {'AMD64', 'X86_64'} else 'Use Windows x64 and Python 3.11 x64.')"
    ))

    if (!$InnoSetupCompiler) { $PortableOnly = $true }

    $buildRoot = if ($BuildRoot) {
        $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($BuildRoot)
    }
    else {
        Join-Path $root '.build\windows'
    }
    $venv = Join-Path $buildRoot 'venv'
    $dist = Join-Path $buildRoot 'dist'
    $env:PYINSTALLER_CONFIG_DIR = Join-Path $buildRoot 'pyinstaller-cache'
    $env:KLS_WINDOWS_ESPEAK_PAYLOAD = if ($EspeakPayload) {
        (Resolve-Path -LiteralPath $EspeakPayload -ErrorAction Stop).Path
    }
    $constraints = Join-Path $root 'requirements-lock-windows.txt'
    $systemCrt = @(Get-Content -LiteralPath (Join-Path $PSScriptRoot 'windows-system-crt.txt') -Encoding ASCII)
    if (!$systemCrt.Count -or @($systemCrt -cnotmatch '^[a-z0-9_]+\.dll$').Count) {
        throw 'Invalid system CRT list in windows-system-crt.txt.'
    }
    $numpyPin = (Select-String -LiteralPath $constraints -Pattern '^numpy==[\d.]+$').Line
    if (!$numpyPin) {
        throw 'Expected a pinned NumPy version in requirements-lock-windows.txt.'
    }
    $modelArgs = @('-r', 'requirements-model-en.txt')
    if ($ModelWheel) {
        $model = Get-Item -LiteralPath $ModelWheel
        $pattern = '^en_core_web_sm @ https://.+/(?<wheel>[^/]+\.whl)#sha256=(?<sha>[a-f0-9]{64})$'
        $modelPin = Select-String -LiteralPath 'requirements-model-en.txt' -Pattern $pattern
        if (!$modelPin -or $model.Name -ne $modelPin.Matches[0].Groups['wheel'].Value -or
            (Get-FileHash -LiteralPath $model.FullName -Algorithm SHA256).Hash -ne $modelPin.Matches[0].Groups['sha'].Value) {
            throw 'The local spaCy model wheel does not match requirements-model-en.txt.'
        }
        $modelArgs = @($model.FullName)
    }

    New-Item -ItemType Directory -Force -Path $buildRoot | Out-Null
    Invoke-Checked $Python ($pythonArgs + @('-m', 'venv', $venv))
    $buildPython = Join-Path $venv 'Scripts\python.exe'
    Invoke-Checked $buildPython (@(
        '-m', 'pip', 'install', '--constraint', $constraints, '.[desktop,speech,dev,build]'
    ) + $modelArgs)
    $numpyVersion = $numpyPin.Split('=')[-1]
    $numpySource = Join-Path $buildRoot 'numpy-source'
    $numpyBuild = Join-Path $buildRoot 'numpy-windows'
    Invoke-Checked $buildPython @(
        '-m', 'pip', 'download', '--only-binary', ':all:', '--no-deps',
        '--dest', $numpySource, $numpyPin
    )
    Invoke-Checked $buildPython @(
        'scripts/build_numpy_windows.py',
        (Join-Path $numpySource "numpy-$numpyVersion-cp311-cp311-win_amd64.whl"),
        $numpyBuild
    )
    Invoke-Checked $buildPython @(
        '-m', 'pip', 'install', '--no-deps', '--force-reinstall',
        (Join-Path $numpyBuild "numpy-$numpyVersion-1klssystemcrt-cp311-cp311-win_amd64.whl")
    )
    Invoke-Checked $buildPython @('-m', 'pip', 'check')
    Invoke-Checked $buildPython @('scripts/check.py')
    Invoke-Checked $buildPython @('-m', 'pytest', '-q', '-m', 'gui')

    $versions = Invoke-Checked $buildPython @(
        '-m', 'pip', 'list', '--format', 'freeze', '--exclude', 'kokoro-listening-studio'
    )
    $versionsPath = Join-Path $buildRoot 'validated-environment.txt'
    $versions | Set-Content -LiteralPath $versionsPath -Encoding UTF8
    Invoke-Checked $buildPython @(
        '-m', 'PyInstaller', '--noconfirm', '--clean', '--workpath',
        (Join-Path $buildRoot 'work'), '--distpath', $dist, 'packaging/studio.spec'
    )
    $appDist = Join-Path $dist 'KokoroListeningStudio'
    $bundledCrt = Get-ChildItem -LiteralPath $appDist -Recurse -File -Filter '*.dll' |
        Where-Object {
            $_.Name -in $systemCrt -or
            $_.Name -match '^(?:ucrtbase|(?:api|ext)-ms-win-.+|msvcp140-[0-9a-f]+)\.dll$'
        } |
        Select-Object -ExpandProperty Name -First 1
    if ($bundledCrt) {
        throw "A system CRT DLL was copied to the portable bundle: $bundledCrt"
    }
    $removedMedia = Get-ChildItem -LiteralPath $appDist -Recurse -File |
        Where-Object { $_.Name -match '^(?:(?:avcodec|avformat|avutil|swresample|swscale)-\d+\.dll|opengl32sw\.dll|libsndfile.*\.dll|ffmpeg.*\.exe|ffmpegmediaplugin\.dll)$' } |
        Select-Object -First 1
    if ($removedMedia) {
        throw "An excluded media or rendering binary was copied: $($removedMedia.Name)"
    }
    $legacyEngine = Get-ChildItem -LiteralPath $appDist -Recurse -File -Filter '*.dll' |
        Where-Object { $_.Name -match '^(?:torch.*|libiomp.*|mkl.*)\.dll$' } |
        Select-Object -First 1
    if ($legacyEngine) {
        throw "A DLL from the legacy inference engine was copied: $($legacyEngine.Name)"
    }
    if (Get-ChildItem -LiteralPath (Join-Path $appDist '_internal') -Filter 'hf_xet*') {
        throw 'Hugging Face Xet must stay out of the Windows bundle. Model downloads use HTTPS.'
    }
    $nativeMedia = Join-Path $appDist '_internal/PySide6/plugins/multimedia/windowsmediaplugin.dll'
    if (!(Test-Path -LiteralPath $nativeMedia -PathType Leaf)) {
        throw 'The native Qt multimedia plugin for Windows is missing.'
    }
    if ($EspeakPayload -and !(Test-Path -LiteralPath (Join-Path $appDist '_internal/espeakng_loader/build-info.json') -PathType Leaf)) {
        throw 'The requested eSpeak build record was omitted from the bundle.'
    }
    Invoke-Checked $buildPython @(
        'scripts/stage_windows_notices.py', $appDist,
        '--numpy-info', (Join-Path $numpyBuild 'NUMPY-BUILD-INFO.json')
    )
    if ($PortableOnly) {
        Write-Host "Portable app: $dist\KokoroListeningStudio\KokoroListeningStudio.exe"
        return
    }

    $version = Invoke-Checked $buildPython @(
        '-c', "from importlib.metadata import version; print(version('kokoro-listening-studio'))"
    )
    $appName = Invoke-Checked $buildPython @(
        '-c', "from kokoro_studio.branding import APP_NAME; print(APP_NAME)"
    )
    $releaseDir = if ($ReleaseRoot) {
        $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($ReleaseRoot)
    }
    else {
        Join-Path $root 'release'
    }
    $retirementManifest = Join-Path $buildRoot 'retired-files.txt'
    $historicalManifests = @(
        (Join-Path $PSScriptRoot 'windows-retired-0.1.3.txt'),
        (Join-Path $PSScriptRoot 'windows-retired-crt.txt')
    )
    # A future bundle can restore an old file without its installer removing it.
    $retiredFiles = @(foreach ($entry in (Get-Content -LiteralPath $historicalManifests -Encoding ASCII)) {
        if ($entry -notmatch '^[0-9a-f]{64} (_internal\\[a-z0-9_.-]+(?:\\[a-z0-9_.-]+)*)$' -or
            ($Matches[1] -split '\\') -contains '..') {
            throw 'Invalid path or hash in windows-retired-0.1.3.txt.'
        }
        if (!(Test-Path -LiteralPath (Join-Path $appDist $Matches[1]) -PathType Leaf)) {
            $entry
        }
    })
    [IO.File]::WriteAllLines($retirementManifest, [string[]]$retiredFiles, [Text.Encoding]::ASCII)
    New-Item -ItemType Directory -Force -Path $releaseDir | Out-Null
    Invoke-Checked $InnoSetupCompiler @(
        "/O$releaseDir", "/DStudioVersion=$version", "/DStudioDistDir=$appDist", "/DStudioAppName=$appName",
        "/DStudioRetiredFiles=$retirementManifest", "/DStudioSystemCrt=$($systemCrt -join ',')",
        'packaging/installer.iss'
    )
    $installer = Join-Path $releaseDir 'KokoroListeningStudio-Setup.exe'
    $hash = (Get-FileHash -LiteralPath $installer -Algorithm SHA256).Hash.ToLowerInvariant()
    "$hash  KokoroListeningStudio-Setup.exe" |
        Set-Content -LiteralPath (Join-Path $releaseDir 'SHA256.txt') -Encoding ASCII
    Copy-Item -LiteralPath $versionsPath -Destination (Join-Path $releaseDir 'validated-environment.txt')
    Write-Host "Installer: $installer"
}
finally {
    $env:PYINSTALLER_CONFIG_DIR = $previousPyInstallerCache
    $env:KLS_WINDOWS_ESPEAK_PAYLOAD = $previousEspeakPayload
    Pop-Location
}
