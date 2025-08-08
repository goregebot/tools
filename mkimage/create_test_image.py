#!/usr/bin/env python3
"""
創建測試用的 Image 檔案
"""

import os

def create_test_image():
    """創建一個測試用的 Image 檔案"""
    
    print("🔧 創建測試用 Image 檔案...")
    
    # 創建一個簡單的測試資料
    # 模擬 Linux kernel image 的開頭
    test_data = b'\x00' * 1024  # 1KB 的零資料
    test_data += b'TEST KERNEL IMAGE DATA' * 100  # 一些測試資料
    test_data += b'\xFF' * 512  # 512 bytes 的 0xFF
    
    # 寫入 Image 檔案
    with open("Image", "wb") as f:
        f.write(test_data)
    
    file_size = len(test_data)
    print(f"✅ 測試 Image 檔案已創建")
    print(f"📊 檔案大小: {file_size:,} bytes")
    print(f"📁 檔案位置: Image")
    
    return True

if __name__ == "__main__":
    create_test_image()
