Clear-Host

Write-Host "========================================" -ForegroundColor Cyan
Write-Host " Telegram GPT Bot" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check virtual environment
if (-Not (Test-Path ".\venv\Scripts\Activate.ps1")) {
    Write-Host "ERROR: virtual environment not found (venv)" -ForegroundColor Red
    Write-Host "Create it with: python -m venv venv" -ForegroundColor Yellow
    exit 1
}

Write-Host "OK: virtual environment found" -ForegroundColor Green

# Activate venv
Write-Host "Activating virtual environment..."
.\venv\Scripts\Activate.ps1

# Check .env
if (-Not (Test-Path ".\.env")) {
    Write-Host "ERROR: .env file not found" -ForegroundColor Red
    Write-Host "Create .env with BOT_TOKEN and OPENAI_API_KEY" -ForegroundColor Yellow
    exit 1
}

Write-Host "OK: .env file found"
Write-Host ""

# Run bot
Write-Host "Starting bot (bot.py)..."
Write-Host ""

python bot.py

Write-Host ""
Write-Host "Bot stopped" -ForegroundColor Red
