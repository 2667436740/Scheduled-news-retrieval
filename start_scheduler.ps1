# 新闻自动获取程序启动脚本
# PowerShell 脚本

# 设置错误处理
$ErrorActionPreference = "Stop"

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "📰 每日新闻自动获取程序" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# 检查Python是否安装
$pythonCheck = $false
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Python已安装: $pythonVersion" -ForegroundColor Green
    $pythonCheck = $true
} catch {
    Write-Host "❌ 未检测到Python，请先安装Python" -ForegroundColor Red
    Write-Host ""
    Read-Host "按任意键退出"
    exit 1
}

# 检查必要的Python包
Write-Host ""
Write-Host "📦 检查必要的Python包..." -ForegroundColor Yellow

$requiredPackages = @('requests', 'beautifulsoup4', 'plyer')
$missingPackages = @()

foreach ($package in $requiredPackages) {
    try {
        $result = python -c "import $package" 2>&1
        if ($LASTEXITCODE -eq 0) {
            Write-Host "  ✅ $package 已安装" -ForegroundColor Green
        } else {
            Write-Host "  ❌ $package 未安装" -ForegroundColor Red
            $missingPackages += $package
        }
    } catch {
        Write-Host "  ❌ $package 未安装" -ForegroundColor Red
        $missingPackages += $package
    }
}

# 安装缺失的包
if ($missingPackages.Count -gt 0) {
    Write-Host ""
    Write-Host "⚠️  需要安装以下包: $($missingPackages -join ', ')" -ForegroundColor Yellow
    $install = Read-Host "是否现在安装？(Y/N)"
    
    if ($install -eq 'Y' -or $install -eq 'y') {
        Write-Host ""
        Write-Host "📥 正在安装必要的包..." -ForegroundColor Yellow
        pip install requests beautifulsoup4 plyer
        Write-Host ""
        Write-Host "✅ 包安装完成！" -ForegroundColor Green
    } else {
        Write-Host ""
        Write-Host "❌ 程序需要这些包才能运行，请手动安装: pip install requests beautifulsoup4 plyer" -ForegroundColor Red
        Write-Host ""
        Read-Host "按任意键退出"
        exit 1
    }
}

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "🚀 启动新闻定时调度器" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "📌 程序将在以下时间自动获取新闻:" -ForegroundColor Yellow
Write-Host "   • 早上 08:00" -ForegroundColor White
Write-Host "   • 下午 14:00" -ForegroundColor White
Write-Host "   • 晚上 20:00" -ForegroundColor White
Write-Host ""
Write-Host "📁 新闻将保存到: news_output 目录" -ForegroundColor Yellow
Write-Host ""
Write-Host "💡 提示: 按 Ctrl+C 可以停止程序" -ForegroundColor Gray
Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# 启动调度器
try {
    python scheduler.py
} catch {
    Write-Host ""
    Write-Host "❌ 程序运行出错: $_" -ForegroundColor Red
    Write-Host ""
    Read-Host "按任意键退出"
    exit 1
}

Write-Host ""
Read-Host "按任意键退出"