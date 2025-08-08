#!/usr/bin/env python3
"""
獨立的 mkimage 實作
基於 U-Boot mkimage 工具的核心功能
"""

import struct
import time
import hashlib
import os
import sys
import argparse
from pathlib import Path

# U-Boot Image Header 常數
IH_MAGIC = 0x27051956  # Image Magic Number
IH_NMLEN = 32          # Image Name Length

# Architecture Types
IH_ARCH_ARM = 2

# OS Types  
IH_OS_LINUX = 5

# Image Types
IH_TYPE_KERNEL = 2

# Compression Types
IH_COMP_NONE = 0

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
    return 0xFFFFFFFF & (~hashlib.crc32(data, 0xFFFFFFFF))

def create_uimage(input_file, output_file, load_addr=0x80008000, entry_point=0x80008000, name="Auto Kernel"):
    """
    創建 uImage 檔案
    
    Args:
        input_file (str): 輸入的 Image 檔案
        output_file (str): 輸出的 uImage 檔案
        load_addr (int): 載入地址
        entry_point (int): 入口點地址
        name (str): Image 名稱
    """
    
    print(f"🔧 開始創建 uImage...")
    print(f"📁 輸入檔案: {input_file}")
    print(f"📁 輸出檔案: {output_file}")
    print(f"📍 載入地址: 0x{load_addr:08X}")
    print(f"📍 入口點: 0x{entry_point:08X}")
    print(f"🏷️  映像名稱: {name}")
    
    # 檢查輸入檔案
    input_path = Path(input_file)
    if not input_path.exists():
        print(f"❌ 錯誤: 找不到輸入檔案: {input_file}")
        return False
    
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
        
        # 檢查輸出檔案
        output_path = Path(output_file)
        if output_path.exists():
            output_size = output_path.stat().st_size
            print(f"✅ uImage 創建成功!")
            print(f"📊 輸出檔案大小: {output_size:,} bytes")
            print(f"📁 輸出位置: {output_path.absolute()}")
            
            # 顯示詳細資訊
            print("\n📋 uImage 詳細資訊:")
            print(f"  Magic Number: 0x{IH_MAGIC:08X}")
            print(f"  Header CRC32: 0x{header_crc:08X}")
            print(f"  Data CRC32: 0x{data_crc:08X}")
            print(f"  Timestamp: {header.ih_time}")
            print(f"  Load Address: 0x{load_addr:08X}")
            print(f"  Entry Point: 0x{entry_point:08X}")
            print(f"  Image Name: {name}")
            
            return True
        else:
            print("❌ 錯誤: uImage 檔案未成功創建")
            return False
            
    except Exception as e:
        print(f"❌ 創建 uImage 時發生錯誤: {e}")
        return False

def main():
    """主程式入口"""
    parser = argparse.ArgumentParser(
        description="獨立的 mkimage 工具 - 創建 U-Boot uImage",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用範例:
  python mkimage_standalone.py Image uImage
  python mkimage_standalone.py -a 0x80008000 -e 0x80008000 -n "My Kernel" Image uImage
        """
    )
    
    parser.add_argument("input_file", help="輸入的 Image 檔案")
    parser.add_argument("output_file", help="輸出的 uImage 檔案")
    parser.add_argument("-a", "--load-addr", type=lambda x: int(x, 0), 
                       default=0x80008000, help="載入地址 (預設: 0x80008000)")
    parser.add_argument("-e", "--entry-point", type=lambda x: int(x, 0),
                       default=0x80008000, help="入口點地址 (預設: 0x80008000)")
    parser.add_argument("-n", "--name", default="Auto Kernel", 
                       help="映像名稱 (預設: Auto Kernel)")
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("🔧 獨立 mkimage 工具 - U-Boot uImage 創建器")
    print("=" * 60)
    
    success = create_uimage(
        args.input_file,
        args.output_file, 
        args.load_addr,
        args.entry_point,
        args.name
    )
    
    print("\n" + "=" * 60)
    if success:
        print("🎉 uImage 創建完成!")
    else:
        print("💥 uImage 創建失敗!")
        sys.exit(1)

if __name__ == "__main__":
    main()
