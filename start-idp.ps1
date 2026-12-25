# Start the local IDP stack. Does not reset PostgreSQL and does not write to F:.
$ErrorActionPreference = "Stop"

$Project = "C:\Users\info\Intelligent-Document-Processing"
$PgData = Join-Path $Project "var\pgdata"
$PgCtl = "F:\PostgreSQL\bin\pg_ctl.exe"
$PgIsReady = "F:\PostgreSQL\bin\pg_isready.exe"
$Python = "F:\idp-envs\backend\Scripts\python.exe"
$TempDir = "D:\IDP-Backup\tmp"

if (-not (Test-Path $TempDir)) {
    New-Item -ItemType Directory -Force -Path $TempDir | Out-Null
}

$env:TEMP = $TempDir
$env:TMP = $TempDir
$env:IDP_TEMP_DIR = $TempDir
$env:EASYOCR_MODEL_DIR = "F:\Intelligent-Document-Processing\models\easyocr"
$env:HF_HOME = "F:\Intelligent-Document-Processing\models\huggingface"
$env:OLLAMA_MODELS = "F:\Intelligent-Document-Processing\models\ollama"
$env:OLLAMA_HOST = "http://127.0.0.1:11434"
$env:OLLAMA_MODEL = "qwen2.5:1.5b"

Write-Host "PostgreSQL de travail: $PgData"
& $PgIsReady -h 127.0.0.1 -p 5432 | Out-Host
if ($LASTEXITCODE -ne 0) {
    if (-not (Test-Path $PgData)) {
        throw "La copie de travail PostgreSQL est absente: $PgData"
    }
    & $PgCtl start -D $PgData -l (Join-Path $Project "var\pg_start.log")
}

$backendListening = Get-NetTCPConnection -LocalPort 8000 -State Listen -ErrorAction SilentlyContinue
if (-not $backendListening) {
    Write-Host "Demarrage FastAPI sur http://127.0.0.1:8000"
    Start-Process -FilePath $Python -ArgumentList "run.py" -WorkingDirectory (Join-Path $Project "backend") -WindowStyle Minimized
} else {
    Write-Host "FastAPI deja en ecoute sur le port 8000"
}

$frontendListening = Get-NetTCPConnection -LocalPort 5173 -State Listen -ErrorAction SilentlyContinue
if (-not $frontendListening) {
    Write-Host "Demarrage React sur http://127.0.0.1:5173"
    $env:npm_config_cache = Join-Path $TempDir "npm-cache"
    Start-Process -FilePath "npm" -ArgumentList "run","dev" -WorkingDirectory (Join-Path $Project "frontend") -WindowStyle Minimized
} else {
    Write-Host "Frontend deja en ecoute sur le port 5173"
}

$optional = Join-Path $Project "start-optional-services.ps1"
if (Test-Path $optional) {
    Write-Host "Services optionnels: Redis, MongoDB, Celery, n8n"
    powershell -ExecutionPolicy Bypass -File $optional
}

Write-Host "Ollama attendu: http://127.0.0.1:11434 modele qwen2.5:1.5b"
Write-Host "Swagger: http://127.0.0.1:8000/docs"
Write-Host "Interface: http://127.0.0.1:5173"
