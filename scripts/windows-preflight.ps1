# HLNA Windows development preflight
# Run from the Assistant_v2 repository root:
#   powershell -ExecutionPolicy Bypass -File .\scripts\windows-preflight.ps1
# For the full upstream Windows installer toolchain:
#   powershell -ExecutionPolicy Bypass -File .\scripts\windows-preflight.ps1 -ForInstaller
#
# This script checks prerequisites and initializes the pinned audit submodule.
# It does not install software, change system settings, or build the application.

[CmdletBinding()]
param(
    [switch]$ForInstaller
)

$ErrorActionPreference = "Stop"
$ExpectedRowBotCommit = "29f38e47f76e41ba86e866b5d91454f4fd4899c1"
$ExpectedNode = "v24.15.0"
$ExpectedNpmMajor = 11
$ExpectedUv = "0.13.8"

function Write-Check {
    param([string]$Name, [bool]$Passed, [string]$Detail)
    $mark = if ($Passed) { "[OK]" } else { "[MISSING]" }
    $colour = if ($Passed) { "Green" } else { "Yellow" }
    Write-Host ("{0,-10} {1}: {2}" -f $mark, $Name, $Detail) -ForegroundColor $colour
}

function Get-CommandPath {
    param([string]$Name)
    $cmd = Get-Command $Name -ErrorAction SilentlyContinue
    if ($cmd) { return $cmd.Source }
    return $null
}

$Root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $Root
$failed = 0

Write-Host ""
Write-Host "HLNA Windows development preflight" -ForegroundColor Cyan
Write-Host "Repository: $Root"
Write-Host ""

$git = Get-CommandPath "git"
if (!$git) {
    Write-Check "Git" $false "Install Git for Windows, then rerun this script."
    $failed++
} else {
    $version = (& git --version 2>&1 | Out-String).Trim()
    Write-Check "Git" $true $version
    Write-Host "Initializing the pinned Row-Bot audit submodule..."
    & git submodule update --init --recursive upstream/row-bot
    if ($LASTEXITCODE -ne 0) { throw "Git could not initialize upstream/row-bot." }
    $actual = (& git -C upstream/row-bot rev-parse HEAD 2>$null | Out-String).Trim()
    if ($actual -eq $ExpectedRowBotCommit) {
        Write-Check "Row-Bot" $true "Pinned source commit $actual"
    } else {
        Write-Check "Row-Bot" $false "Expected $ExpectedRowBotCommit but found '$actual'. Do not build from an unpinned source."
        $failed++
    }
}

$node = Get-CommandPath "node"
if (!$node) {
    Write-Check "Node.js" $false "Install Node.js $ExpectedNode for the frontend build."
    $failed++
} else {
    $nodeVersion = (& node --version 2>&1 | Out-String).Trim()
    $ok = $nodeVersion -eq $ExpectedNode
    Write-Check "Node.js" $ok "Found $nodeVersion; exact required version is $ExpectedNode."
    if (!$ok) { $failed++ }
}

$npm = Get-CommandPath "npm"
if (!$npm) {
    Write-Check "npm" $false "Install npm 11.x (normally bundled with the pinned Node.js release)."
    $failed++
} else {
    $npmVersion = (& npm --version 2>&1 | Out-String).Trim()
    $npmMajor = 0
    if ($npmVersion -match "^(\d+)\.") { $npmMajor = [int]$Matches[1] }
    $ok = $npmMajor -eq $ExpectedNpmMajor
    Write-Check "npm" $ok "Found $npmVersion; required major is $ExpectedNpmMajor."
    if (!$ok) { $failed++ }
}

$py = Get-CommandPath "py"
if (!$py) {
    Write-Check "Python" $false "Install Python 3.13.2 (recommended pinned build version) or Python >=3.12,<3.14 for development."
    $failed++
} else {
    $pythonInfo = & py -3.13 -c "import sys; print('.'.join(map(str, sys.version_info[:3])))" 2>$null
    $pythonExit = $LASTEXITCODE
    if ($pythonExit -ne 0 -and !$ForInstaller) {
        $pythonInfo = & py -3.12 -c "import sys; print('.'.join(map(str, sys.version_info[:3])))" 2>$null
        $pythonExit = $LASTEXITCODE
    }
    if ($pythonExit -eq 0) {
        $pythonInfo = ($pythonInfo | Out-String).Trim()
        if ($ForInstaller) {
            $ok = $pythonInfo -eq "3.13.2"
            Write-Check "Python" $ok "Found Python $pythonInfo; installer builder defaults to 3.13.2."
        } else {
            $ok = $pythonInfo -match "^3\.(12|13)\."
            Write-Check "Python" $ok "Found Python $pythonInfo; project supports >=3.12,<3.14."
        }
        if (!$ok) { $failed++ }
    } else {
        Write-Check "Python" $false "Python 3.13 was not found through the Windows py launcher."
        $failed++
    }
}


# WebView2 Evergreen Runtime is required to host the desktop UI. Check both
# documented per-machine and per-user EdgeUpdate client locations.
$webView2Client = "{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"
$webView2Keys = @(
    "HKLM:\SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\$webView2Client",
    "HKCU:\Software\Microsoft\EdgeUpdate\Clients\$webView2Client"
)
$webView2Version = $null
foreach ($key in $webView2Keys) {
    try {
        $value = (Get-ItemProperty -Path $key -Name "pv" -ErrorAction Stop).pv
        if ($value -and $value -ne "0.0.0.0") {
            $webView2Version = [string]$value
            break
        }
    } catch {
        # A missing registry key simply means this installation scope is absent.
    }
}
$hasWebView2 = !!$webView2Version
$webView2Detail = if ($hasWebView2) { "Evergreen Runtime $webView2Version detected." } else { "WebView2 Evergreen Runtime not detected. Install Microsoft's Evergreen Bootstrapper (per-user install is supported), then rerun." }
Write-Check "WebView2" $hasWebView2 $webView2Detail
if (!$hasWebView2) { $failed++ }

# The upstream installer builder invokes 'python' from PATH and imports Tcl/Tk
# to construct the embedded runtime. The py launcher check above alone is not
# sufficient evidence that this command and its Tk files are available.
$pythonCmd = Get-CommandPath "python"
if (!$pythonCmd) {
    Write-Check "python PATH" $false "The installer builder requires python.exe on PATH in addition to the Windows py launcher."
    $failed++
} else {
    $pythonProbe = & python -c "import sys; print('.'.join(map(str, sys.version_info[:3])))" 2>$null
    $pythonProbeExit = $LASTEXITCODE
    $pythonPathVersion = ($pythonProbe | Out-String).Trim()
    if ($ForInstaller) {
        $pythonPathOk = ($pythonProbeExit -eq 0 -and $pythonPathVersion -eq "3.13.2")
    } else {
        $pythonPathOk = ($pythonProbeExit -eq 0 -and $pythonPathVersion -match "^3\.(12|13)\.")
    }
    Write-Check "python PATH" $pythonPathOk "Found Python $pythonPathVersion at $pythonCmd."
    if (!$pythonPathOk) { $failed++ }

    if ($ForInstaller -and $pythonPathOk) {
        & python -c "import tkinter; tkinter.Tcl().eval('info patchlevel')" *> $null
        $tkOk = ($LASTEXITCODE -eq 0)
        Write-Check "Tcl/Tk" $tkOk "The installer builder needs Tcl/Tk matching the embedded Python patch version."
        if (!$tkOk) { $failed++ }
    }
}

$uv = Get-CommandPath "uv"
if (!$uv) {
    Write-Check "uv" $false "Install Astral uv; CI pins version $ExpectedUv."
    $failed++
} else {
    $uvVersionText = (& uv --version 2>&1 | Out-String).Trim()
    $uvVersion = ""
    if ($uvVersionText -match "uv ([0-9.]+)") { $uvVersion = $Matches[1] }
    $ok = $uvVersion -eq $ExpectedUv
    Write-Check "uv" $ok "Found '$uvVersionText'; CI pins uv $ExpectedUv. Review before changing the lock environment."
    if (!$ok) { $failed++ }
}

if ($ForInstaller) {
    $vswhere = Join-Path ${env:ProgramFiles(x86)} "Microsoft Visual Studio\Installer\vswhere.exe"
    $hasCpp = $false
    if (Test-Path $vswhere) {
        $vsPath = & $vswhere -latest -products "*" -requires Microsoft.VisualStudio.Component.VC.Tools.x86.x64 -property installationPath 2>$null
        $hasCpp = !!$vsPath
    }
    Write-Check "MSVC C++" $hasCpp "Visual Studio Build Tools with the C++ x64 workload are required by installer/build_installer.ps1."
    if (!$hasCpp) { $failed++ }

    $isccCandidates = @(
        (Join-Path ${env:ProgramFiles(x86)} "Inno Setup 6\ISCC.exe"),
        (Join-Path $env:ProgramFiles "Inno Setup 6\ISCC.exe")
    )
    $iscc = $isccCandidates | Where-Object { Test-Path $_ } | Select-Object -First 1
    Write-Check "Inno Setup" ([bool]$iscc) "Inno Setup 6 compiler is required to create the self-contained Windows installer."
    if (!$iscc) { $failed++ }
}

Write-Host ""
if ($failed -eq 0) {
    Write-Host "Preflight passed for the requested scope." -ForegroundColor Green
    Write-Host "This checks prerequisites only; it does not claim that the application has built or passed runtime tests."
} else {
    Write-Host "$failed prerequisite check(s) need attention." -ForegroundColor Yellow
    Write-Host "No application build was started. Resolve the items above, then rerun this preflight."
    exit 1
}
