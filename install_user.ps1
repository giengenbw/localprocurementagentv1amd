param([string]$InstallRoot="D:\LocalProcurementAI",[switch]$SkipModel)
$ErrorActionPreference="Stop"
Write-Host "Installing to $InstallRoot (no administrator rights required)"
New-Item -ItemType Directory -Force -Path $InstallRoot,"$InstallRoot\runtime","$InstallRoot\models","$InstallRoot\data"|Out-Null
if(-not(Get-Command py -ErrorAction SilentlyContinue)){throw "Python 3.12 is not available. Ask IT for a per-user Python 3.12 installation, or download the official installer and choose Install for me only."}
$release=Invoke-RestMethod "https://api.github.com/repos/ggml-org/llama.cpp/releases/latest"
$asset=$release.assets|Where-Object{$_.name -match 'bin-win-cpu-x64\.zip$'}|Select-Object -First 1
if(-not $asset){throw "Windows CPU x64 llama.cpp package not found"}
$zip="$env:TEMP\llama-cpp.zip";Invoke-WebRequest $asset.browser_download_url -OutFile $zip;Expand-Archive $zip "$InstallRoot\runtime" -Force
$model="$InstallRoot\models\Qwen3-1.7B-Q4_K_M.gguf"
if(-not $SkipModel -and -not(Test-Path $model)){Invoke-WebRequest "https://huggingface.co/ggml-org/Qwen3-1.7B-GGUF/resolve/main/Qwen3-1.7B-Q4_K_M.gguf" -OutFile $model}
if(-not(Test-Path .venv)){py -3.12 -m venv .venv}
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
if(-not(Test-Path .env)){Copy-Item .env.example .env}
Write-Host "Done. Next: start_local_llm.bat, then run_app.bat" -ForegroundColor Green
