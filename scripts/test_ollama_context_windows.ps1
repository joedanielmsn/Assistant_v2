[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$Model,
    [ValidateNotNullOrEmpty()]
    [string]$BaseUrl = "http://127.0.0.1:11434",
    [ValidateRange(1, 3)]
    [int]$Runs = 1,
    [ValidateRange(30, 1800)]
    [int]$TimeoutSec = 900,
    [ValidateRange(32, 256)]
    [int]$MaxOutputTokens = 64,
    [int[]]$Contexts = @(8192, 16384, 24576, 32768),
    [ValidateNotNullOrEmpty()]
    [string]$Prompt = "Briefly explain why a larger context window can help an assistant work with longer conversations and documents. Be factual and concise."
)

$ErrorActionPreference = "Stop"
if ($Contexts.Count -eq 0) { throw "At least one context size is required." }
$uniqueContexts = @($Contexts | Sort-Object -Unique)
foreach ($context in $uniqueContexts) {
    if ($context -lt 2048 -or $context -gt 262144) {
        throw "Context sizes must be between 2048 and 262144 tokens."
    }
}

$parsedBase = $null
if (-not [Uri]::TryCreate($BaseUrl, [UriKind]::Absolute, [ref]$parsedBase)) { throw "BaseUrl must be an absolute URL." }
$isLoopback = $parsedBase.Host -ieq "localhost"
$ipAddress = $null
if (-not $isLoopback -and [System.Net.IPAddress]::TryParse($parsedBase.Host, [ref]$ipAddress)) {
    $isLoopback = [System.Net.IPAddress]::IsLoopback($ipAddress)
}
if ($parsedBase.Scheme -ne "http" -or -not $isLoopback) { throw "This test only permits an HTTP loopback Ollama endpoint." }
if ($parsedBase.UserInfo -or $parsedBase.Query -or $parsedBase.Fragment -or ($parsedBase.AbsolutePath -ne "/")) {
    throw "BaseUrl must be a loopback origin without credentials, query, fragment or path."
}
$origin = $parsedBase.GetLeftPart([UriPartial]::Authority).TrimEnd("/")

Write-Host "Checking local Ollama service..."
$tags = Invoke-RestMethod -Method Get -Uri ($origin + "/api/tags") -TimeoutSec 15
$requestedLatest = if ($Model.Contains(":")) { $Model } else { $Model + ":latest" }
$match = @($tags.models | Where-Object { $_.name -eq $Model -or $_.name -eq $requestedLatest })
if ($match.Count -eq 0) {
    $available = @($tags.models | ForEach-Object { $_.name }) -join ", "
    throw "Model '$Model' is not installed. This script never downloads models. Installed models: $available"
}
$resolvedModel = $match[0].name

Write-Host ("Model: " + $resolvedModel)
Write-Host ("Context sizes: " + ($uniqueContexts -join ", "))
Write-Host ("Runs per size: " + $Runs)
Write-Host ("Maximum generated tokens per run: " + $MaxOutputTokens)
Write-Host "Each request sets Ollama options.num_ctx temporarily; no Modelfile or model is changed."
Write-Warning "This short-prompt sweep checks allocation and throughput, not full-window capacity or long-context quality."

$measurements = @()
foreach ($context in $uniqueContexts) {
    Write-Host ""
    Write-Host ("Testing num_ctx=" + $context + "...")
    for ($run = 1; $run -le $Runs; $run++) {
        $payload = @{
            model = $resolvedModel
            messages = @(
                @{ role = "system"; content = "You are HLNA. Be accurate, concise, and do not invent model specifications." },
                @{ role = "user"; content = $Prompt }
            )
            stream = $false
            options = @{ num_ctx = $context; num_predict = $MaxOutputTokens }
            keep_alive = "5m"
        }
        $body = $payload | ConvertTo-Json -Depth 6 -Compress
        $watch = [System.Diagnostics.Stopwatch]::StartNew()
        $result = Invoke-RestMethod -Method Post -Uri ($origin + "/api/chat") -ContentType "application/json" -Body $body -TimeoutSec $TimeoutSec
        $watch.Stop()
        if ($null -eq $result.eval_count -or $null -eq $result.eval_duration) {
            throw "Ollama did not return generation metrics for context $context."
        }

        $evalSeconds = [double]$result.eval_duration / 1000000000.0
        $tokensPerSecond = if ($evalSeconds -gt 0) { [double]$result.eval_count / $evalSeconds } else { 0.0 }
        $loadSeconds = if ($null -ne $result.load_duration) { [double]$result.load_duration / 1000000000.0 } else { $null }
        $totalSeconds = if ($null -ne $result.total_duration) { [double]$result.total_duration / 1000000000.0 } else { $null }

        $snapshotContext = $null; $modelBytes = $null; $vramBytes = $null
        try {
            $processes = Invoke-RestMethod -Method Get -Uri ($origin + "/api/ps") -TimeoutSec 15
            $running = @($processes.models | Where-Object { $_.name -eq $resolvedModel -or $_.model -eq $resolvedModel })
            if ($running.Count -gt 0) {
                $snapshotContext = $running[0].context_length
                $modelBytes = $running[0].size
                $vramBytes = $running[0].size_vram
            }
        }
        catch { Write-Warning ("Could not read /api/ps snapshot: " + $_.Exception.Message) }

        $measurements += [pscustomobject]@{
            ContextRequested = $context
            ContextReported = $snapshotContext
            Run = $run
            PromptTokens = $result.prompt_eval_count
            GeneratedTokens = [int]$result.eval_count
            TokensPerSecond = [math]::Round($tokensPerSecond, 2)
            GenerationSeconds = [math]::Round($evalSeconds, 3)
            ModelLoadSeconds = if ($null -ne $loadSeconds) { [math]::Round($loadSeconds, 3) } else { $null }
            TotalSeconds = if ($null -ne $totalSeconds) { [math]::Round($totalSeconds, 3) } else { $null }
            WallSeconds = [math]::Round($watch.Elapsed.TotalSeconds, 3)
            ModelBytes = $modelBytes
            VRAMBytes = $vramBytes
        }

        if ($null -eq $snapshotContext) { Write-Warning "Ollama did not report a running-model context snapshot." }
        elseif ([int]$snapshotContext -ne $context) {
            Write-Warning ("Requested context " + $context + " but /api/ps reports " + $snapshotContext + ". Treat this row as unverified.")
        }
    }
}

Write-Host ""
Write-Host "Context sweep results:"
$measurements | Format-Table -AutoSize
Write-Host ""
Write-Host "ContextReported should match ContextRequested for a setting to be confirmed."
Write-Host "Compare VRAMBytes and TokensPerSecond across sizes; VRAMBytes is not total GPU use or total system memory."
Write-Host "Short-prompt results do not measure performance near a full context window."
Write-Host "No model downloads, Modelfile edits, or persistent Ollama settings are performed."
