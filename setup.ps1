Write-Host "=== Daily Tracker Setup ===" -ForegroundColor Cyan
Write-Host ""

# Backend setup
Write-Host "[1/3] Setting up Python backend..." -ForegroundColor Yellow
Set-Location -LiteralPath "$PSScriptRoot\backend"

if (-not (Test-Path -LiteralPath "venv")) {
    python -m venv venv
    Write-Host "  Created virtual environment" -ForegroundColor Green
}

& .\venv\Scripts\pip install -r requirements.txt
Write-Host "  Python dependencies installed" -ForegroundColor Green

if (-not (Test-Path -LiteralPath ".env")) {
    Copy-Item -LiteralPath ".env.example" -Destination ".env"
    Write-Host "  Created .env file from .env.example" -ForegroundColor Green
    Write-Host "  IMPORTANT: Edit backend\.env and add your Twilio credentials!" -ForegroundColor Yellow
}

# Frontend setup
Write-Host "[2/3] Setting up React frontend..." -ForegroundColor Yellow
Set-Location -LiteralPath "$PSScriptRoot\frontend"

if (-not (Test-Path -LiteralPath "node_modules")) {
    npm install
    Write-Host "  Node dependencies installed" -ForegroundColor Green
}

Write-Host "[3/3] Setup complete!" -ForegroundColor Cyan
Write-Host ""
Write-Host "=== How to Run ===" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. Edit backend\.env with your Twilio credentials (or leave blank to skip WhatsApp)" -ForegroundColor White
Write-Host "2. Start backend (in one terminal):" -ForegroundColor White
Write-Host "   cd daily-tracker\backend" -ForegroundColor Gray
Write-Host "   .\venv\Scripts\python run.py" -ForegroundColor Gray
Write-Host ""
Write-Host "3. Start frontend (in another terminal):" -ForegroundColor White
Write-Host "   cd daily-tracker\frontend" -ForegroundColor Gray
Write-Host "   npm run dev" -ForegroundColor Gray
Write-Host ""
Write-Host "4. Open http://localhost:3000 in your browser" -ForegroundColor White
Write-Host ""
Write-Host "=== WhatsApp Bot Setup (Twilio) ===" -ForegroundColor Cyan
Write-Host "1. Sign up at https://console.twilio.com" -ForegroundColor White
Write-Host "2. Get a WhatsApp-enabled number" -ForegroundColor White
Write-Host "3. Set webhook URL: https://your-domain/api/whatsapp/webhook" -ForegroundColor White
Write-Host "4. Add credentials to backend\.env" -ForegroundColor White
