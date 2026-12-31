# Step 4B native Windows PowerShell 5.1 launcher. Does not run E1.
[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'

$repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..\..')).Path
$python = Join-Path $repo 'ai\venv\Scripts\python.exe'
$helper = Join-Path $PSScriptRoot 'resume_step4b.py'
$expectedDigest = '0a109f422b47e3a30ba2b10eca18548e944e8a23073ee3f3e947efcf3c45e59f'
$modelName = 'nomic-embed-text:latest'
$snapshotManifest = Join-Path $repo 'evaluation\results\lawaid_e1_e4_exploratory\corpus_snapshot_manifest.json'

if (-not (Test-Path -LiteralPath $python -PathType Leaf)) { throw "Project Python interpreter missing: $python" }
if (-not (Test-Path -LiteralPath $helper -PathType Leaf)) { throw "Resume helper missing: $helper" }
if (-not (Test-Path -LiteralPath $snapshotManifest -PathType Leaf)) { throw "Existing isolated snapshot manifest missing: $snapshotManifest" }

# Verify local Ollama API before invoking Python retrieval orchestration.
$tags = Invoke-RestMethod -Uri 'http://127.0.0.1:11434/api/tags' -TimeoutSec 15
$model = @($tags.models | Where-Object { $_.name -eq $modelName -or $_.model -eq $modelName })
if ($model.Count -ne 1) { throw "Expected exactly one $modelName tag; found $($model.Count). No experiments started." }
if ([string]$model[0].digest -cne $expectedDigest) {
    throw "Model digest mismatch. Expected $expectedDigest, observed $($model[0].digest). No experiments started."
}

# Ollama 0.40.x supports /api/embeddings. This is a single small local check.
$body = @{ model = $modelName; prompt = 'Step 4B local embedding dimension verification.' } | ConvertTo-Json -Compress
$embedding = Invoke-RestMethod -Uri 'http://127.0.0.1:11434/api/embeddings' -Method Post -ContentType 'application/json' -Body $body -TimeoutSec 30
if ($null -eq $embedding.embedding -or $embedding.embedding.Count -ne 768) {
    $observed = if ($null -eq $embedding.embedding) { 0 } else { $embedding.embedding.Count }
    throw "Embedding test dimension mismatch: expected 768, observed $observed. No experiments started."
}
Write-Output "Verified $modelName digest $($model[0].digest); test embedding dimension $($embedding.embedding.Count)."

$env:PYTHONPATH = $repo
Push-Location $repo
try {
    & $python $helper
    if ($LASTEXITCODE -ne 0) { throw "E2-E4 resume helper exited with code $LASTEXITCODE" }
}
finally { Pop-Location }
