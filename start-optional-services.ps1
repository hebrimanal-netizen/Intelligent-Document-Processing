# Start Redis, MongoDB, Celery worker and n8n from C:. Does not write to F:.
$ErrorActionPreference = "Stop"
$Root = "C:\Users\info\Intelligent-Document-Processing\var\opt"
$Python = "F:\idp-envs\backend\Scripts\python.exe"
$Backend = "C:\Users\info\Intelligent-Document-Processing\backend"

$redis = Join-Path $Root "redis7\Redis-7.4.2-Windows-x64-msys2\redis-server.exe"
if (-not (Test-Path $redis)) {
    $redis = Join-Path $Root "redis\redis-server.exe"
}
if (Test-Path $redis) {
    $listening = Get-NetTCPConnection -LocalPort 6379 -State Listen -ErrorAction SilentlyContinue
    if (-not $listening) {
        $data = Join-Path $Root "redis-data"
        New-Item -ItemType Directory -Force -Path $data | Out-Null
        Start-Process -FilePath $redis -ArgumentList "--port","6379","--bind","127.0.0.1","--dir",$data -WorkingDirectory (Join-Path $Root "redis") -WindowStyle Hidden
        Write-Host "Redis demarre sur 127.0.0.1:6379"
    } else {
        Write-Host "Redis deja en ecoute"
    }
}

$mongod = Get-ChildItem -Path (Join-Path $Root "mongodb") -Filter "mongod.exe" -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1
if ($mongod) {
    $listening = Get-NetTCPConnection -LocalPort 27017 -State Listen -ErrorAction SilentlyContinue
    if (-not $listening) {
        $db = Join-Path $Root "mongodb-data"
        $log = Join-Path $Root "mongodb-log\mongod.log"
        New-Item -ItemType Directory -Force -Path $db, (Split-Path $log) | Out-Null
        Start-Process -FilePath $mongod.FullName -ArgumentList "--dbpath",$db,"--bind_ip","127.0.0.1","--port","27017","--logpath",$log,"--wiredTigerCacheSizeGB","0.5" -WindowStyle Hidden
        Write-Host "MongoDB demarre sur 127.0.0.1:27017"
    } else {
        Write-Host "MongoDB deja en ecoute"
    }
}

$celeryListening = Get-CimInstance Win32_Process -Filter "Name='python.exe'" | Where-Object { $_.CommandLine -match "celery" -and $_.CommandLine -match "app.celery_app" }
if (-not $celeryListening) {
    $env:PYTHONPATH = $Backend
    Start-Process -FilePath $Python -ArgumentList "-m","celery","-A","app.celery_app","worker","--pool=solo","--loglevel=INFO" -WorkingDirectory $Backend -WindowStyle Minimized
    Write-Host "Worker Celery demarre"
} else {
    Write-Host "Worker Celery deja present"
}

$n8nCmd = Join-Path $Root "n8n\node_modules\.bin\n8n.cmd"
if (Test-Path $n8nCmd) {
    $listening = Get-NetTCPConnection -LocalPort 5678 -State Listen -ErrorAction SilentlyContinue
    if (-not $listening) {
        $env:N8N_USER_FOLDER = Join-Path $Root "n8n-data"
        $env:N8N_DIAGNOSTICS_ENABLED = "false"
        $env:N8N_BLOCK_ENV_ACCESS_IN_NODE = "false"
        $env:N8N_HOST = "127.0.0.1"
        $env:N8N_PORT = "5678"
        Start-Process -FilePath $n8nCmd -ArgumentList "start" -WorkingDirectory (Join-Path $Root "n8n") -WindowStyle Minimized
        Write-Host "n8n demarre sur http://127.0.0.1:5678"
    } else {
        Write-Host "n8n deja en ecoute"
    }
}
