# One-command local setup for Open-Voice-Drafter / nammakural-v2 (Windows PowerShell).
# Creates .venv (Python 3.11, matching the Dockerfile), installs pinned backend deps,
# installs pinned frontend deps and builds the studio UI that FastAPI serves at /.
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)

$py = if (Get-Command py -ErrorAction SilentlyContinue) { "py -3.11" } else { "python" }
$ver = Invoke-Expression "$py -c `"import sys; print('%d.%d' % sys.version_info[:2])`""
if ($ver -ne "3.11") { Write-Warning "Expected Python 3.11 (Dockerfile parity); found $ver. Continuing." }

if (-not (Test-Path .venv)) { Invoke-Expression "$py -m venv .venv" }
& .\.venv\Scripts\python.exe -m pip install --upgrade pip -q
& .\.venv\Scripts\python.exe -m pip install -r requirements.lock.txt -q

Push-Location frontend
npm ci --no-audit --no-fund
npm run build
Pop-Location

Write-Host "`nReady. Run:  .\.venv\Scripts\python.exe -m uvicorn backend.api.app:app --port 8000"
Write-Host "Then open http://localhost:8000  (tests: .\.venv\Scripts\python.exe -m pytest -q tests)"
