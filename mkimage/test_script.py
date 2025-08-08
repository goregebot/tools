#!/usr/bin/env python3
"""
簡單測試腳本
"""

print("🔧 uImage Generator Tool - 測試版本")
print("Python 腳本運行正常!")

# 測試模組導入
try:
    import subprocess
    import os
    import sys
    import argparse
    from pathlib import Path
    print("✅ 所有必要模組導入成功")
except ImportError as e:
    print(f"❌ 模組導入失敗: {e}")

# 測試基本功能
def test_basic_functions():
    print("\n📋 測試基本功能:")
    
    # 測試路徑檢查
    current_dir = Path(".")
    print(f"📁 當前目錄: {current_dir.absolute()}")
    
    # 列出目錄內容
    files = list(current_dir.glob("*"))
    print(f"📂 目錄內容: {len(files)} 個檔案")
    for file in files:
        print(f"  - {file.name}")
    
    # 檢查 mkimage.exe
    mkimage_path = Path("mkimage.exe")
    if mkimage_path.exists():
        print("✅ 找到 mkimage.exe")
    else:
        print("❌ 未找到 mkimage.exe (這是正常的，需要另外取得)")
    
    # 檢查 Image 檔案
    image_path = Path("Image")
    if image_path.exists():
        print("✅ 找到 Image 檔案")
    else:
        print("❌ 未找到 Image 檔案 (這是正常的，需要使用者提供)")

if __name__ == "__main__":
    test_basic_functions()
    print("\n🎉 測試完成!")
