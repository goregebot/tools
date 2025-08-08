#!/usr/bin/env python3
"""
uImage Generator Tool
將 Linux Image 檔自動轉換為 uImage，支援 U-Boot 使用
包含獨立的 mkimage 實作，無需外部依賴
"""

import subprocess
import os
import sys
import argparse
import struct
import time
import zlib
from pathlib import Path

# U-Boot Image Header 常數
IH_MAGIC = 0x27051956  # Image Magic Number
IH_NMLEN = 32          # Image Name Length
IH_ARCH_ARM = 2        # Architecture: ARM
IH_OS_LINUX = 5        # OS: Linux
IH_TYPE_KERNEL = 2     # Image Type: kernel
IH_COMP_NONE = 0       # Compression: none

class UBootImageHeader:
    """U-Boot Image Header 結構"""

    def __init__(self):
        self.ih_magic = IH_MAGIC
        self.ih_hcrc = 0        # Header CRC32
        self.ih_time = 0        # Image Creation Timestamp
        self.ih_size = 0        # Image Data Size
        self.ih_load = 0        # Data Load Address
        self.ih_ep = 0          # Entry Point Address
        self.ih_dcrc = 0        # Image Data CRC32
        self.ih_os = IH_OS_LINUX
        self.ih_arch = IH_ARCH_ARM
        self.ih_type = IH_TYPE_KERNEL
        self.ih_comp = IH_COMP_NONE
        self.ih_name = b""      # Image Name

    def pack(self):
        """打包 header 為 binary 格式"""
        # 確保名稱不超過限制
        name = self.ih_name[:IH_NMLEN-1]
        name = name.ljust(IH_NMLEN, b'\x00')

        # 打包 header (不包含 CRC)
        header_data = struct.pack('>I', self.ih_magic)  # Magic (big-endian)
        header_data += struct.pack('>I', 0)             # Header CRC (稍後計算)
        header_data += struct.pack('>I', self.ih_time)  # Timestamp
        header_data += struct.pack('>I', self.ih_size)  # Data Size
        header_data += struct.pack('>I', self.ih_load)  # Load Address
        header_data += struct.pack('>I', self.ih_ep)    # Entry Point
        header_data += struct.pack('>I', self.ih_dcrc)  # Data CRC
        header_data += struct.pack('B', self.ih_os)     # OS
        header_data += struct.pack('B', self.ih_arch)   # Architecture
        header_data += struct.pack('B', self.ih_type)   # Type
        header_data += struct.pack('B', self.ih_comp)   # Compression
        header_data += name                              # Name

        return header_data

def crc32(data):
    """計算 CRC32 校驗和"""
    return 0xFFFFFFFF & (~zlib.crc32(data, 0xFFFFFFFF))

def check_mkimage_exists():
    """檢查 mkimage.exe 是否存在（現在是可選的）"""
    mkimage_path = Path("mkimage.exe")
    if mkimage_path.exists():
        print("✅ 找到外部 mkimage.exe，將優先使用")
        return True
    else:
        print("💡 未找到外部 mkimage.exe，將使用內建實作")
        return False

def check_image_exists(image_path):
    """檢查 Image 檔是否存在"""
    if not Path(image_path).exists():
        print(f"❌ 錯誤: 找不到 Image 檔案: {image_path}")
        print("請確保 Image 檔案存在於指定路徑")
        return False
    return True

def create_uimage_builtin(input_file, output_file, load_addr=0x80008000, entry_point=0x80008000, name="Auto Kernel"):
    """
    使用內建實作創建 uImage 檔案

    Args:
        input_file (str): 輸入的 Image 檔案
        output_file (str): 輸出的 uImage 檔案
        load_addr (int): 載入地址
        entry_point (int): 入口點地址
        name (str): Image 名稱
    """

    print(f"🔧 使用內建 mkimage 實作...")
    print(f"📍 載入地址: 0x{load_addr:08X}")
    print(f"📍 入口點: 0x{entry_point:08X}")
    print(f"🏷️  映像名稱: {name}")

    try:
        # 讀取輸入檔案
        print("📖 讀取輸入檔案...")
        with open(input_file, 'rb') as f:
            image_data = f.read()

        image_size = len(image_data)
        print(f"📊 映像大小: {image_size:,} bytes")

        # 計算資料 CRC32
        print("🔢 計算資料 CRC32...")
        data_crc = crc32(image_data)
        print(f"🔢 資料 CRC32: 0x{data_crc:08X}")

        # 創建 header
        print("📋 創建 U-Boot header...")
        header = UBootImageHeader()
        header.ih_time = int(time.time())
        header.ih_size = image_size
        header.ih_load = load_addr
        header.ih_ep = entry_point
        header.ih_dcrc = data_crc
        header.ih_name = name.encode('utf-8')

        # 打包 header (不含 header CRC)
        header_data = header.pack()

        # 計算 header CRC32 (跳過 magic 和 hcrc 欄位)
        print("🔢 計算 header CRC32...")
        header_for_crc = header_data[8:]  # 跳過 magic (4 bytes) 和 hcrc (4 bytes)
        header_crc = crc32(header_for_crc)
        print(f"🔢 Header CRC32: 0x{header_crc:08X}")

        # 更新 header 中的 CRC
        header_data = header_data[:4] + struct.pack('>I', header_crc) + header_data[8:]

        # 寫入輸出檔案
        print("💾 寫入 uImage 檔案...")
        with open(output_file, 'wb') as f:
            f.write(header_data)  # 寫入 header
            f.write(image_data)   # 寫入 image 資料

        return True

    except Exception as e:
        print(f"❌ 創建 uImage 時發生錯誤: {e}")
        return False

def generate_uimage(image_path="Image", output_path="uImage"):
    """
    產生 uImage 檔案

    Args:
        image_path (str): 輸入的 Image 檔案路徑
        output_path (str): 輸出的 uImage 檔案路徑
    """
    print("🚀 開始轉換 Linux Image 為 uImage...")
    print(f"📁 輸入檔案: {image_path}")
    print(f"📁 輸出檔案: {output_path}")

    # 檢查輸入檔案
    if not check_image_exists(image_path):
        return False

    # 檢查是否有外部 mkimage.exe
    has_external_mkimage = check_mkimage_exists()

    if has_external_mkimage:
        # 使用外部 mkimage.exe
        return generate_uimage_external(image_path, output_path)
    else:
        # 使用內建實作
        success = create_uimage_builtin(image_path, output_path)

        # 檢查輸出檔案
        if success and Path(output_path).exists():
            file_size = Path(output_path).stat().st_size
            print(f"✅ 成功! uImage 已產生")
            print(f"📊 檔案大小: {file_size:,} bytes")
            print(f"📁 輸出位置: {Path(output_path).absolute()}")
            return True
        else:
            print("❌ 錯誤: uImage 檔案未成功產生")
            return False

def generate_uimage_external(image_path, output_path):
    """使用外部 mkimage.exe 產生 uImage"""

    # 建立 mkimage 指令
    cmd = [
        "mkimage.exe",
        "-A", "arm",           # Architecture: ARM
        "-O", "linux",         # OS: Linux
        "-T", "kernel",        # Type: kernel
        "-C", "none",          # Compression: none
        "-a", "0x80008000",    # Load Address
        "-e", "0x80008000",    # Entry Point
        "-n", "Auto Kernel",   # Image Name
        "-d", image_path,      # Data file (input)
        output_path            # Output file
    ]

    print("\n⚙️  執行外部 mkimage 指令:")
    print(" ".join(cmd))
    print()

    try:
        # 執行 mkimage 指令
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)

        # 顯示 mkimage 輸出
        if result.stdout:
            print("📋 mkimage 輸出:")
            print(result.stdout)

        # 檢查輸出檔案是否成功產生
        if Path(output_path).exists():
            file_size = Path(output_path).stat().st_size
            print(f"✅ 成功! uImage 已產生")
            print(f"📊 檔案大小: {file_size:,} bytes")
            print(f"📁 輸出位置: {Path(output_path).absolute()}")
            return True
        else:
            print("❌ 錯誤: uImage 檔案未成功產生")
            return False

    except subprocess.CalledProcessError as e:
        print(f"❌ mkimage 執行失敗 (返回碼: {e.returncode})")
        if e.stdout:
            print("標準輸出:", e.stdout)
        if e.stderr:
            print("錯誤輸出:", e.stderr)
        return False
    except FileNotFoundError:
        print("❌ 錯誤: 無法執行 mkimage.exe")
        print("請確保 mkimage.exe 存在且可執行")
        return False
    except Exception as e:
        print(f"❌ 未預期的錯誤: {e}")
        return False

def main():
    """主程式入口"""
    parser = argparse.ArgumentParser(
        description="將 Linux Image 檔轉換為 uImage",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用範例:
  python make_uimage.py                    # 轉換 Image -> uImage
  python make_uimage.py custom_kernel.img  # 轉換指定檔案
        """
    )
    
    parser.add_argument(
        "input_file", 
        nargs="?", 
        default="Image",
        help="輸入的 Image 檔案路徑 (預設: Image)"
    )
    
    parser.add_argument(
        "-o", "--output",
        default="uImage",
        help="輸出的 uImage 檔案路徑 (預設: uImage)"
    )
    
    args = parser.parse_args()
    
    print("=" * 50)
    print("🔧 uImage Generator Tool")
    print("=" * 50)
    
    success = generate_uimage(args.input_file, args.output)
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 轉換完成!")
    else:
        print("💥 轉換失敗!")
        sys.exit(1)
    
    # 在 Windows 環境下暫停，讓使用者看到結果
    if os.name == 'nt':
        input("\n按 Enter 鍵結束...")

if __name__ == "__main__":
    main()
