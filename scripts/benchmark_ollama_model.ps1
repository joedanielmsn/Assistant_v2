[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [ValidateNotNullOrEmpty()]
    [string]$Model,
    [ValidateNotNullOrEmpty()]
    [string]$BaseUrl = "http://127.0.0.1:11434",
    [ValidateRange(1, 5)]
    [int]$Runs = 2,
    [ValidateRange(30, 1800)]
    [int]$TimeoutSec = 600,
    [ValidateRange(32, 1024)]
    [int]$MaxOutputTokens = 256,
    [ValidateNotNullOrEmpty()]
    [string]$Prompt = "Explain in a clear, detailed way why model loading time and token generation speed are different measurements. Give a practical example and keep the answer factual."
)

$ErrorActionPreference = "Stop"
$parsedBase = $null
if (-not [Uri]::TryCreate($BaseUrl, [UriKind]::Absolute, [ref]$parsedBase)) {
    throw "BaseUrl must be an absolute URL."
}
$isLoopback = $parsedBase.Host -ieq "localhost"
$ipAddress = $null
if (-not $isLoopback -and [System.Net.IPAddress]::TryParse($parsedBase.Host, [ref]$ipAddress)) {
    $isLoopback = [System.Net.IPAddress]::IsLoopback($ipAddress)
}
if ($parsedBase.Scheme -ne "http" -or -not $isLoopback) {
    throw "This benchmark only permits an HTTP loopback Ollama endpoint."
}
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

Write-Host ("Benchmarking installed model: " + $resolvedModel)
Write-Host ("Runs: " + $Runs + " (the first run may include model loading)")
Write-Host ("Maximum generated tokens per run: " + $MaxOutputTokens)
Write-Host "No model settings are changed; the model's existing Modelfile defaults are used."

$measurements = @()
for ($run = 1; $run -le $Runs; $run++) {
    $payload = @{
        model = $resolvedModel
        messages = @(
            @{ role = "system"; content = "You are HLNA. Be accurate; do not invent model specifications or capabilities. State uncertainty when facts are unavailable." },
            @{ role = "user"; content = $Prompt }
        )
        stream = $false
        options = @{ num_predict = $MaxOutputTokens }
        keep_alive = "5m"
    }
    $body = $payload | ConvertTo-Json -Depth 5 -Compress
    $watch = [System.Diagnostics.Stopwatch]::StartNew()
    $result = Invoke-RestMethod -Method Post -Uri ($origin + "/api/chat") -ContentType "application/json" -Body $body -TimeoutSec $TimeoutSec
    $watch.Stop()

    if ($null -eq $result.eval_count -or $null -eq $result.eval_duration) {
        throw "Ollama did not return eval_count and eval_duration; cannot calculate generation throughput."
    }

    $evalCount = [double]$result.eval_count
    $evalDurationNs = [double]$result.eval_duration
    $evalSeconds = $evalDurationNs / 1000000000.0
    $tokensPerSecond = if ($evalSeconds -gt 0) { $evalCount / $evalSeconds } else { 0.0 }
    $loadSeconds = if ($null -ne $result.load_duration) { [double]$result.load_duration / 1000000000.0 } else { $null }
    $totalSeconds = if ($null -ne $result.total_duration) { [double]$result.total_duration / 1000000000.0 } else { $null }

    $measurements += [pscustomobject]@{
        Run = $run
        Model = $resolvedModel
        PromptTokens = $result.prompt_eval_count
        GeneratedTokens = [int]$evalCount
        GenerationSeconds = [math]::Round($evalSeconds, 3)
        TokensPerSecond = [math]::Round($tokensPerSecond, 2)
        ModelLoadSeconds = if ($null -ne $loadSeconds) { [math]::Round($loadSeconds, 3) } else { $null }
        TotalSeconds = if ($null -ne $totalSeconds) { [math]::Round($totalSeconds, 3) } else { $null }
        WallSeconds = [math]::Round($watch.Elapsed.TotalSeconds, 3)
    }
}

Write-Host ""
Write-Host "Generation benchmark (eval_count / eval_duration):"
$measurements | Format-Table -AutoSize

Write-Host ""
Write-Host "Current Ollama process snapshot:"
try {
    $processes = Invoke-RestMethod -Method Get -Uri ($origin + "/api/ps") -TimeoutSec 15
    $running = @($processes.models | Where-Object { $_.name -eq $resolvedModel -or $_.model -eq $resolvedModel })
    if ($running.Count -gt 0) {
        $running | ForEach-Object {
            [pscustomobject]@{
                Model = $_.name
                ModelBytes = $_.size
                VRAMBytes = $_.size_vram
                ContextLength = $_.context_length
                ExpiresAt = $_.expires_at
            }
        } | Format-List
        Write-Host "VRAMBytes is the model's reported VRAM allocation, not a complete GPU-utilisation measurement."
    }
    else {
        Write-Host "The benchmark model is not present in the process snapshot."
    }
}
catch {
    Write-Warning ("Could not read Ollama process details: " + $_.Exception.Message)
}

Write-Host ""
Write-Host "Compare TokensPerSecond across models. ModelLoadSeconds and WallSeconds include different overheads and should not be treated as generation throughput."
