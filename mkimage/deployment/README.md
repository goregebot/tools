# uImage Generator Tool

本工具可在 Windows 環境中，點擊 .exe 或透過命令列，將 Linux Image 檔自動轉換為 uImage，支援 U-Boot 使用。

## 📁 專案目錄結構

```
uimage-generator/
├── make_uimage.py      ← Python 源碼
├── make_uimage.exe     ← 自動轉換器（打包後產生）
├── mkimage.exe         ← U-Boot mkimage 工具（需另外取得）
├── Image               ← 待轉換的 Linux kernel image（使用者提供）
├── setup_venv.bat      ← 虛擬環境設置腳本
├── build_exe.bat       ← 打包腳本
├── requirements.txt    ← Python 依賴清單
└── README.md           ← 使用說明（本檔）
```

## 🚀 快速開始

### 方法一：使用已打包的 EXE（推薦）

1. **取得 mkimage.exe**（見下方說明）
2. **準備檔案結構**：
   ```
   your-folder/
   ├── make_uimage.exe
   ├── mkimage.exe
   └── Image
   ```
3. **執行轉換**：
   - 雙擊 `make_uimage.exe`
   - 或命令列：`make_uimage.exe`

### 方法二：從源碼執行

1. **設置虛擬環境**：
   ```bash
   # 執行設置腳本
   setup_venv.bat
   
   # 或手動設置
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **執行 Python 腳本**：
   ```bash
   # 啟動虛擬環境
   venv\Scripts\activate
   
   # 執行轉換
   python make_uimage.py
   
   # 或指定檔案
   python make_uimage.py custom_kernel.img
   ```

3. **打包成 EXE**：
   ```bash
   # 執行打包腳本
   build_exe.bat
   
   # 或手動打包
   pyinstaller --onefile make_uimage.py
   ```

## 🛠️ 取得 mkimage.exe

### 方法一：透過 MSYS2（推薦）

1. **安裝 MSYS2**：
   - 下載：https://www.msys2.org/
   - 安裝後開啟 MSYS2 終端

2. **安裝 U-Boot tools**：
   ```bash
   pacman -S mingw-w64-x86_64-uboot-tools
   ```

3. **複製 mkimage.exe**：
   ```bash
   # 檔案位置通常在：
   C:\msys64\mingw64\bin\mkimage.exe
   ```

### 方法二：從其他來源

- 確保來源可信
- 檢查檔案完整性
- 建議使用官方或知名開源專案提供的版本

## ✅ 使用方式

### 基本使用

```bash
# 轉換 Image -> uImage
make_uimage.exe

# 指定輸入檔案
make_uimage.exe my_kernel.img

# 指定輸出檔案
python make_uimage.py -o my_uimage.bin
```

### 參數說明

```bash
python make_uimage.py [輸入檔案] [-o 輸出檔案]

參數:
  輸入檔案          待轉換的 Image 檔案 (預設: Image)
  -o, --output     輸出的 uImage 檔案 (預設: uImage)
  -h, --help       顯示說明
```

## ⚙️ mkimage 參數說明

工具使用以下預設參數：

```bash
mkimage.exe \
  -A arm \           # Architecture: ARM
  -O linux \         # OS: Linux  
  -T kernel \        # Type: kernel
  -C none \          # Compression: none
  -a 0x80008000 \    # Load Address
  -e 0x80008000 \    # Entry Point
  -n "Auto Kernel" \ # Image Name
  -d Image \         # Input file
  uImage             # Output file
```

## 🔄 流程圖

```mermaid
flowchart TD
    A[開始] --> B{檢查 mkimage.exe}
    B -- 否 --> E1[顯示錯誤：缺少 mkimage.exe]
    B -- 是 --> C{檢查 Image 檔}
    C -- 否 --> E2[顯示錯誤：缺少 Image 檔]
    C -- 是 --> D[執行 mkimage 指令]
    D --> F{轉換成功？}
    F -- 是 --> G[顯示成功訊息]
    F -- 否 --> E3[顯示轉換錯誤]
    G --> H[結束]
    E1 --> H
    E2 --> H  
    E3 --> H
```

## 🐛 常見問題

### Q: 找不到 mkimage.exe
**A:** 請確保 mkimage.exe 與 make_uimage.exe 在同一目錄下

### Q: 找不到 Image 檔案
**A:** 請確保 Image 檔案存在，或使用正確的檔案路徑

### Q: 轉換失敗
**A:** 檢查：
- Image 檔案是否為有效的 kernel image
- mkimage.exe 是否可執行
- 磁碟空間是否足夠

### Q: 虛擬環境問題
**A:** 重新執行 `setup_venv.bat` 或手動重建虛擬環境

## 📋 系統需求

- **作業系統**：Windows 7/8/10/11
- **Python**：3.7+ （僅開發時需要）
- **磁碟空間**：至少 50MB
- **權限**：一般使用者權限即可

## 🔧 開發資訊

- **語言**：Python 3
- **打包工具**：PyInstaller
- **依賴**：無外部依賴（標準庫）
- **授權**：MIT License

## 📞 支援

如有問題或建議，請：
1. 檢查本 README 的常見問題
2. 確認檔案結構正確
3. 檢查錯誤訊息內容
