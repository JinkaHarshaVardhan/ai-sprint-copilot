# Start backend + frontend for the A2A chat UI (two terminals).
$Root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $Root

Write-Host "AI Sprint Copilot — Chat UI" -ForegroundColor Cyan
Write-Host ""
Write-Host "Terminal 1 — Backend (port 8000):" -ForegroundColor Yellow
Write-Host "  uvicorn scripts.backend.app:app --reload"
Write-Host ""
Write-Host "Terminal 2 — Frontend (port 5500):" -ForegroundColor Yellow
Write-Host "  cd frontend"
Write-Host "  python -m http.server 5500"
Write-Host ""
Write-Host "Then open: http://127.0.0.1:5500/chat/index.html" -ForegroundColor Green
Write-Host ""

$startBackend = Read-Host "Start backend in this window now? (y/n)"
if ($startBackend -eq "y") {
    uvicorn scripts.backend.app:app --reload
}
