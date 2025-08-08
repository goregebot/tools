@echo off
echo ========================================
echo 打包 uImage Generator 為 EXE 檔案
echo ========================================

REM 檢查虛擬環境是否存在
if not exist "venv\Scripts\activate.bat" (
    echo ❌ 錯誤: 找不到虛擬環境
    echo 請先執行 setup_venv.bat 來設置虛擬環境
    pause
    exit /b 1
)

REM 啟動虛擬環境
echo 🔧 啟動虛擬環境...
call venv\Scripts\activate.bat

REM 檢查 PyInstaller 是否安裝
pyinstaller --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 錯誤: PyInstaller 未安裝
    echo 正在安裝 PyInstaller...
    pip install pyinstaller
)

REM 清理之前的建置
if exist "dist" rmdir /s /q dist
if exist "build" rmdir /s /q build
if exist "make_uimage.spec" del make_uimage.spec

echo.
echo 📦 開始打包...
pyinstaller --onefile --console --name make_uimage make_uimage.py

REM 檢查是否成功
if exist "dist\make_uimage.exe" (
    echo.
    echo ✅ 打包成功!
    echo 📁 EXE 檔案位置: dist\make_uimage.exe
    echo.
    echo 📋 部署檔案清單:
    echo   - dist\make_uimage.exe  ^(主程式^)
    echo   - mkimage.exe          ^(需要另外取得^)
    echo   - Image                ^(使用者提供的 kernel image^)
    echo.
    echo 💡 提示: 將 make_uimage.exe 和 mkimage.exe 放在同一目錄下使用
) else (
    echo ❌ 打包失敗!
    echo 請檢查錯誤訊息
)

echo.
pause
