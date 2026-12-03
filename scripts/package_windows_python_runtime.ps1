[CmdletBinding()]
param(
    [string]$RepositoryRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
)

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"

# Quote one argument using the Windows C runtime command-line parsing rules.
# This is used only on .NET Framework, where ProcessStartInfo.ArgumentList is absent.
function ConvertTo-WindowsProcessArgument {
    param([Parameter(Mandatory = $true)][string]$Argument)

    if ($Argument.Length -gt 0 -and $Argument -notmatch '[\s"]') {
        return $Argument
    }

    $builder = [System.Text.StringBuilder]::new()
    [void]$builder.Append([char]34)
    $backslashes = 0
    foreach ($character in $Argument.ToCharArray()) {
        if ($character -eq [char]92) {
            $backslashes++
            continue
        }
        if ($character -eq [char]34) {
            for ($index = 0; $index -lt (2 * $backslashes + 1); $index++) {
                [void]$builder.Append([char]92)
            }
            [void]$builder.Append([char]34)
        } else {
            for ($index = 0; $index -lt $backslashes; $index++) {
                [void]$builder.Append([char]92)
            }
            [void]$builder.Append($character)
        }
        $backslashes = 0
    }
    # Backslashes immediately before the closing quote must be doubled.
    for ($index = 0; $index -lt (2 * $backslashes); $index++) {
        [void]$builder.Append([char]92)
    }
    [void]$builder.Append([char]34)
    return $builder.ToString()
}

$pythonVersion = "3.14.10"
$archiveName = "python-3.14.10-embeddable-amd64.zip"
$archiveUrl = "https://www.python.org/ftp/python/3.14.10/$archiveName"
$archiveSha256 = "b553e7dac884469b40e0740bb527271c3378f700b427e0485835f1bb6424361c"
$resourceRoot = Join-Path $RepositoryRoot "desktop/app/resources/python"
$cacheRoot = Join-Path ([System.IO.Path]::GetTempPath()) "hlna-python-runtime-$pythonVersion"
$downloadPath = Join-Path $cacheRoot $archiveName
$extractRoot = Join-Path $cacheRoot "extracted"
$sourceRoot = Join-Path $RepositoryRoot "src/hlna"

if (-not (Test-Path (Join-Path $sourceRoot "__init__.py"))) {
    throw "HLNA Python source package was not found at $sourceRoot"
}
New-Item -ItemType Directory -Force -Path $cacheRoot | Out-Null
if (-not (Test-Path $downloadPath)) {
    Invoke-WebRequest -Uri $archiveUrl -OutFile $downloadPath
}
$actualHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $downloadPath).Hash.ToLowerInvariant()
if ($actualHash -ne $archiveSha256) {
    Remove-Item -Force -LiteralPath $downloadPath
    throw "CPython archive SHA-256 mismatch. Expected $archiveSha256; got $actualHash"
}

if (Test-Path $extractRoot) { Remove-Item -Recurse -Force $extractRoot }
New-Item -ItemType Directory -Force -Path $extractRoot | Out-Null
Expand-Archive -LiteralPath $downloadPath -DestinationPath $extractRoot -Force

$requiredFiles = @("python.exe", "python314.dll", "python3.dll", "python314.zip", "python314._pth", "LICENSE.txt")
foreach ($name in $requiredFiles) {
    if (-not (Test-Path (Join-Path $extractRoot $name) -PathType Leaf)) {
        throw "Required CPython embeddable file is missing: $name"
    }
}

if (Test-Path $resourceRoot) { Remove-Item -Recurse -Force $resourceRoot }
New-Item -ItemType Directory -Force -Path $resourceRoot | Out-Null
Copy-Item -Path (Join-Path $extractRoot "*") -Destination $resourceRoot -Recurse -Force

# Keep Python isolated from global/user packages and load only the bundled
# standard library plus the read-only HLNA application archive.
$pth = "python314.zip`r`n.`r`nhlna-runtime.zip`r`n"
[System.IO.File]::WriteAllText(
    (Join-Path $resourceRoot "python314._pth"),
    $pth,
    [System.Text.UTF8Encoding]::new($false)
)

# Create a stable ZIP containing only the first-party HLNA package.
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
$runtimeZip = Join-Path $resourceRoot "hlna-runtime.zip"
if (Test-Path $runtimeZip) { Remove-Item -Force $runtimeZip }
$fileStream = [System.IO.File]::Open($runtimeZip, [System.IO.FileMode]::CreateNew)
try {
    $zip = [System.IO.Compression.ZipArchive]::new(
        $fileStream,
        [System.IO.Compression.ZipArchiveMode]::Create,
        $false
    )
    try {
        $files = Get-ChildItem -LiteralPath $sourceRoot -File -Recurse |
            Where-Object {
                $_.Extension -ne ".pyc" -and
                $_.FullName -notmatch '[\\/]+__pycache__[\\/]'
            } |
            Sort-Object { $_.FullName.Substring($sourceRoot.Length).Replace([string][char]92, "/") }
        foreach ($file in $files) {
            $relative = $file.FullName.Substring($sourceRoot.Length).TrimStart([char[]]@([char]92, [char]47)).Replace([string][char]92, "/")
            $entryName = "hlna/$relative"
            $entry = $zip.CreateEntry($entryName, [System.IO.Compression.CompressionLevel]::Optimal)
            $entry.LastWriteTime = [DateTimeOffset]::new(1980, 1, 1, 0, 0, 0, [TimeSpan]::Zero)
            $input = [System.IO.File]::OpenRead($file.FullName)
            try {
                $output = $entry.Open()
                try { $input.CopyTo($output) } finally { $output.Dispose() }
            } finally { $input.Dispose() }
        }
    } finally { $zip.Dispose() }
} finally { $fileStream.Dispose() }

# Produce file-level provenance and integrity metadata for the exact staged
# payload. The manifest intentionally excludes itself from its own hash list.
$stagedFiles = Get-ChildItem -LiteralPath $resourceRoot -File -Recurse |
    Sort-Object { $_.FullName.Substring($resourceRoot.Length).Replace([string][char]92, "/") }
$fileRecords = foreach ($file in $stagedFiles) {
    $relative = $file.FullName.Substring($resourceRoot.Length).TrimStart([char[]]@([char]92, [char]47)).Replace([string][char]92, "/")
    [ordered]@{
        path = $relative
        size_bytes = $file.Length
        sha256 = (Get-FileHash -Algorithm SHA256 -LiteralPath $file.FullName).Hash.ToLowerInvariant()
    }
}
$manifest = [ordered]@{
    schema_version = 1
    target = "x86_64-pc-windows-msvc"
    python_version = $pythonVersion
    python_distribution = "CPython official Windows embeddable package"
    source_url = $archiveUrl
    source_archive = $archiveName
    source_archive_sha256 = $archiveSha256
    runtime_entrypoint = "python.exe -I -S -B -m hlna.app.sidecar"
    python_search_path = @("python314.zip", ".", "hlna-runtime.zip")
    package_source = "src/hlna"
    license_notice = "LICENSE.txt"
    files = @($fileRecords)
}
# Exercise the actual staged runtime from a path containing spaces and Unicode,
# with hostile global Python environment variables. No system Python is used.
$smokeRoot = Join-Path ([System.IO.Path]::GetTempPath()) "HLNA Runtime Ω Smoke Test"
if (Test-Path $smokeRoot) { Remove-Item -Recurse -Force $smokeRoot }
New-Item -ItemType Directory -Force -Path $smokeRoot | Out-Null
Copy-Item -Path (Join-Path $resourceRoot "*") -Destination $smokeRoot -Recurse -Force
$dataRoot = Join-Path $smokeRoot "User Data Ω"
New-Item -ItemType Directory -Force -Path $dataRoot | Out-Null

$oldPythonHome = $env:PYTHONHOME
$oldPythonPath = $env:PYTHONPATH
$oldPythonUserBase = $env:PYTHONUSERBASE
$oldPath = $env:PATH
$env:PATH = Join-Path $env:TEMP "hlna-empty-path"
$env:PYTHONHOME = Join-Path $env:TEMP "invalid-python-home"
$env:PYTHONPATH = Join-Path $env:TEMP "untrusted-python-path"
$env:PYTHONUSERBASE = Join-Path $env:TEMP "untrusted-python-userbase"
$process = $null
$processStarted = $false
$startupTimer = [System.Diagnostics.Stopwatch]::StartNew()
$idleWorkingSetBytes = 0L
try {
    $start = [System.Diagnostics.ProcessStartInfo]::new()
    $start.FileName = Join-Path $smokeRoot "python.exe"
    $start.WorkingDirectory = $smokeRoot
    $start.UseShellExecute = $false
    $start.RedirectStandardInput = $true
    $start.RedirectStandardOutput = $true
    $start.RedirectStandardError = $true
    $processArguments = @("-I", "-S", "-B", "-m", "hlna.app.sidecar", "--data-dir", $dataRoot)
    # ProcessStartInfo.ArgumentList is available on modern .NET but not on
    # Windows PowerShell 5.1/.NET Framework. Detect it by reflection so this
    # script works in both environments without weakening argument boundaries.
    $argumentListProperty = $start.GetType().GetProperty("ArgumentList")
    if ($null -ne $argumentListProperty) {
        $argumentList = $argumentListProperty.GetValue($start, $null)
        foreach ($arg in $processArguments) {
            [void]$argumentList.Add($arg)
        }
    } else {
        $quotedArguments = foreach ($arg in $processArguments) {
            ConvertTo-WindowsProcessArgument -Argument $arg
        }
        $start.Arguments = $quotedArguments -join " "
    }
    $process = [System.Diagnostics.Process]::new()
    $process.StartInfo = $start
    if (-not $process.Start()) { throw "Could not start staged CPython runtime" }
    $processStarted = $true
    $readyTask = $process.StandardOutput.ReadLineAsync()
    if (-not $readyTask.Wait([TimeSpan]::FromSeconds(20))) {
        $process.Kill()
        throw "Packaged Python sidecar did not send its readiness frame within 20 seconds"
    }
    $readyLine = $readyTask.GetAwaiter().GetResult()
    if (-not $readyLine) {
        $stderr = $process.StandardError.ReadToEnd()
        throw "Packaged Python sidecar exited before readiness: $stderr"
    }
    $ready = $readyLine | ConvertFrom-Json
    if ($ready.kind -ne "ready" -or $ready.protocol_version -ne 1) {
        throw "Packaged Python sidecar returned an invalid readiness frame: $readyLine"
    }
    $startupTimer.Stop()
    $idleWorkingSetBytes = [long]$process.WorkingSet64
    $process.StandardInput.Close()
    if (-not $process.WaitForExit(10000)) {
        $process.Kill()
        throw "Packaged Python sidecar did not exit after parent stdin closed"
    }
    if ($process.ExitCode -ne 0) {
        $stderr = $process.StandardError.ReadToEnd()
        throw "Packaged Python sidecar exited with code $($process.ExitCode): $stderr"
    }
} finally {
    if ($process -and $processStarted -and -not $process.HasExited) {
        $process.Kill()
        $process.WaitForExit()
    }
    if ($process) { $process.Dispose() }
    $env:PYTHONHOME = $oldPythonHome
    $env:PYTHONPATH = $oldPythonPath
    $env:PYTHONUSERBASE = $oldPythonUserBase
    $env:PATH = $oldPath
}

# Record approximate CI-only measurements after the actual packaged runtime has
# reached readiness. These are regression signals, not release-machine promises.
$manifest.runtime_payload_bytes = [long](($stagedFiles | Measure-Object -Property Length -Sum).Sum)
if ($manifest.runtime_payload_bytes -le 0) {
    throw "Staged runtime payload size could not be measured"
}
$manifest.microsoft_runtime_dlls = @(
    $stagedFiles |
        Where-Object { $_.Name -match "^(vcruntime|msvcp).*\.dll$" } |
        ForEach-Object { $_.Name }
)
$manifest.cold_start_to_ready_ms = [math]::Round($startupTimer.Elapsed.TotalMilliseconds, 2)
$manifest.idle_working_set_bytes = $idleWorkingSetBytes
$manifestPath = Join-Path $resourceRoot "runtime-manifest.json"
$manifest | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $manifestPath -Encoding utf8

Write-Host "Packaged CPython $pythonVersion sidecar staged and smoke-tested."
Write-Host "Resource directory: $resourceRoot"
Write-Host "Runtime archive SHA-256: $archiveSha256"
Write-Host "Staged runtime bytes: $($manifest.runtime_payload_bytes)"
Write-Host "Microsoft runtime DLLs: $($manifest.microsoft_runtime_dlls -join ', ')"
Write-Host "Cold start to ready (CI): $($manifest.cold_start_to_ready_ms) ms"
Write-Host "Idle working set sample (CI): $($manifest.idle_working_set_bytes) bytes"
