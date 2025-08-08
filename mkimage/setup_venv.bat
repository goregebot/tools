@echo off
echo ========================================
echo 設置 uImage Generator 虛擬環境
echo ========================================

REM 檢查 Python 是否安裝
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 錯誤: 找不到 Python
    echo 請先安裝 Python 3.7 或更新版本
    echo 下載位置: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo ✅ Python 已安裝
python --version

REM 創建虛擬環境
echo.
echo 📦 創建虛擬環境...
python -m venv venv

REM 啟動虛擬環境
echo.
echo 🔧 啟動虛擬環境...
call venv\Scripts\activate.bat

REM 升級 pip
echo.
echo ⬆️  升級 pip...
python -m pip install --upgrade pip

REM 安裝 PyInstaller (用於打包)
echo.
echo 📥 安裝 PyInstaller...
pip install pyinstaller

echo.
echo ✅ 虛擬環境設置完成!
echo.
echo 使用方式:
echo 1. 啟動虛擬環境: venv\Scripts\activate.bat
echo 2. 執行腳本: python make_uimage.py
echo 3. 打包成 exe: pyinstaller --onefile make_uimage.py
echo.
pause
