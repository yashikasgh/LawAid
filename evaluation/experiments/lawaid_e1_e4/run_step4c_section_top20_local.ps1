# Native Windows PowerShell 5.1 launcher for a new additive Step 4C run.
# E1 is reused from its already complete section-level artifact; this launcher does not run E1.
[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'

$repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..\..')).Path
$python = Join-Path $repo 'ai\venv\Scripts\python.exe'
$runner = Join-Path $PSScriptRoot 'run_step4c_section_top20.py'
$expectedDigest = '0a109f422b47e3a30ba2b10eca18548e944e8a23073ee3f3e947efcf3c45e59f'
$modelName = 'nomic-embed-text:latest'

if (-not (Test-Path -LiteralPath $python -PathType Leaf)) { throw "Project Python interpreter missing: $python" }
if (-not (Test-Path -LiteralPath $runner -PathType Leaf)) { throw "Step 4C runner missing: $runner" }

$tags = Invoke-RestMethod -Uri 'http://127.0.0.1:11434/api/tags' -TimeoutSec 15
$model = @($tags.models | Where-Object { $_.name -eq $modelName -or $_.model -eq $modelName })
if ($model.Count -ne 1) { throw "Expected exactly one $modelName tag; found $($model.Count). No run started." }
if ([string]$model[0].digest -cne $expectedDigest) {
    throw "Digest mismatch. Expected $expectedDigest, observed $($model[0].digest). No run started."
}

$body = @{ model = $modelName; prompt = 'Step 4C local embedding dimension verification.' } | ConvertTo-Json -Compress
$embedding = Invoke-RestMethod -Uri 'http://127.0.0.1:11434/api/embeddings' -Method Post -ContentType 'application/json' -Body $body -TimeoutSec 30
if ($null -eq $embedding.embedding -or $embedding.embedding.Count -ne 768) {
    $observed = if ($null -eq $embedding.embedding) { 0 } else { $embedding.embedding.Count }
    throw "Embedding test failed: expected 768 dimensions, observed $observed. No run started."
}
Write-Output "Verified $modelName digest $($model[0].digest), dimension $($embedding.embedding.Count)."

$env:PYTHONPATH = $repo
Push-Location $repo
try {
    & $python $runner
    if ($LASTEXITCODE -ne 0) { throw "Step 4C runner exited with code $LASTEXITCODE" }
}
finally { Pop-Location }
