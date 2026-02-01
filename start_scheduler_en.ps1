# News Auto Fetcher Launcher Script
# PowerShell Script

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Daily News Auto Fetcher" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Check Python installation
try {
    $pythonVersion = python --version 2>&1
    Write-Host "OK Python installed: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "ERROR Python not found, please install Python first" -ForegroundColor Red
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

# Check required Python packages
Write-Host ""
Write-Host "Checking required Python packages..." -ForegroundColor Yellow

$requiredPackages = @('requests', 'bs4', 'plyer')
$missingPackages = @()

foreach ($package in $requiredPackages) {
    try {
        $result = python -c "import $package" 2>&1
        if ($LASTEXITCODE -eq 0) {
            Write-Host "  OK $package installed" -ForegroundColor Green
        } else {
            Write-Host "  X $package not installed" -ForegroundColor Red
            $missingPackages += $package
        }
    } catch {
        Write-Host "  X $package not installed" -ForegroundColor Red
        $missingPackages += $package
    }
}

# Install missing packages
if ($missingPackages.Count -gt 0) {
    Write-Host ""
    Write-Host "WARNING Need to install: $($missingPackages -join ', ')" -ForegroundColor Yellow
    $install = Read-Host "Install now? (Y/N)"
    
    if ($install -eq 'Y' -or $install -eq 'y') {
        Write-Host ""
        Write-Host "Installing required packages..." -ForegroundColor Yellow
        pip install requests beautifulsoup4 plyer
        Write-Host ""
        Write-Host "OK Packages installed!" -ForegroundColor Green
    } else {
        Write-Host ""
        Write-Host "ERROR Please install manually: pip install requests beautifulsoup4 plyer" -ForegroundColor Red
        Write-Host ""
        Read-Host "Press Enter to exit"
        exit 1
    }
}

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Starting News Scheduler" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Schedule:" -ForegroundColor Yellow
Write-Host "   - 08:00 AM" -ForegroundColor White
Write-Host "   - 02:00 PM" -ForegroundColor White
Write-Host "   - 08:00 PM" -ForegroundColor White
Write-Host ""
Write-Host "Output: news_output directory" -ForegroundColor Yellow
Write-Host ""
Write-Host "Press Ctrl+C to stop" -ForegroundColor Gray
Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Start scheduler
python scheduler.py

Write-Host ""
Read-Host "Press Enter to exit"