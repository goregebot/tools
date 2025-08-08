# uImage Generator 虛擬環境設置腳本 (PowerShell 版本)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "設置 uImage Generator 虛擬環境" -ForegroundColor Cyan  
Write-Host "========================================" -ForegroundColor Cyan

# 檢查 Python 是否安裝
try {
    $pythonVersion = python --version 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✅ Python 已安裝: $pythonVersion" -ForegroundColor Green
    } else {
        throw "Python not found"
    }
} catch {
    Write-Host "❌ 錯誤: 找不到 Python" -ForegroundColor Red
    Write-Host "請先安裝 Python 3.7 或更新版本" -ForegroundColor Yellow
    Write-Host "下載位置: https://www.python.org/downloads/" -ForegroundColor Yellow
    Read-Host "按 Enter 鍵結束"
    exit 1
}

# 創建虛擬環境
Write-Host ""
Write-Host "📦 創建虛擬環境..." -ForegroundColor Yellow
python -m venv venv

if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ 虛擬環境創建失敗" -ForegroundColor Red
    Read-Host "按 Enter 鍵結束"
    exit 1
}

# 啟動虛擬環境並安裝依賴
Write-Host ""
Write-Host "🔧 啟動虛擬環境並安裝依賴..." -ForegroundColor Yellow

# 在虛擬環境中執行命令
& "venv\Scripts\python.exe" -m pip install --upgrade pip
& "venv\Scripts\pip.exe" install pyinstaller

Write-Host ""
Write-Host "✅ 虛擬環境設置完成!" -ForegroundColor Green
Write-Host ""
Write-Host "使用方式:" -ForegroundColor Cyan
Write-Host "1. 啟動虛擬環境: venv\Scripts\Activate.ps1" -ForegroundColor White
Write-Host "2. 執行腳本: python make_uimage.py" -ForegroundColor White  
Write-Host "3. 打包成 exe: pyinstaller --onefile make_uimage.py" -ForegroundColor White
Write-Host ""

# 測試腳本
Write-Host "🧪 測試 Python 腳本..." -ForegroundColor Yellow
& "venv\Scripts\python.exe" test_script.py

Write-Host ""
Read-Host "按 Enter 鍵結束"
