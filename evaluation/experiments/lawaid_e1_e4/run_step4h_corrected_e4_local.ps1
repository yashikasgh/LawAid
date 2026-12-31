# Run corrected exploratory E4 only on the local Windows machine.
[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..\..')).Path
$python = Join-Path $repo 'ai\venv\Scripts\python.exe'
$runner = Join-Path $PSScriptRoot 'run_step4h_corrected_e4.py'
$expected = '0a109f422b47e3a30ba2b10eca18548e944e8a23073ee3f3e947efcf3c45e59f'
if (-not (Test-Path -LiteralPath $python)) { throw 'LawAid Python environment not found.' }
$tags = Invoke-RestMethod 'http://127.0.0.1:11434/api/tags' -TimeoutSec 15
$model = @($tags.models | Where-Object { $_.name -eq 'nomic-embed-text:latest' -or $_.model -eq 'nomic-embed-text:latest' })
if ($model.Count -ne 1 -or $model[0].digest -cne $expected) { throw 'Required model digest not verified.' }
$body = @{ model = 'nomic-embed-text:latest'; input = 'Step 4H dimension verification' } | ConvertTo-Json -Compress
$embedding = Invoke-RestMethod 'http://127.0.0.1:11434/api/embed' -Method Post -ContentType 'application/json' -Body $body -TimeoutSec 30
if ($embedding.embeddings.Count -ne 1 -or $embedding.embeddings[0].Count -ne 768) { throw 'Expected one 768-dimensional embedding.' }
$env:PYTHONPATH = $repo
Push-Location $repo
try {
    & $python $runner
    if ($LASTEXITCODE -ne 0) { throw "Corrected E4 exited with code $LASTEXITCODE" }
} finally { Pop-Location }
