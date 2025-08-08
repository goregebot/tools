#!/usr/bin/env python3
"""
提取 mkimage.exe 從 MSYS2 套件
"""

import tarfile
import os
import shutil
from pathlib import Path

def extract_mkimage():
    """從 MSYS2 套件中提取 mkimage.exe"""
    
    print("🔧 開始提取 mkimage.exe...")
    
    # 檢查套件檔案是否存在
    package_file = "u-boot-tools.pkg.tar.zst"
    if not Path(package_file).exists():
        print(f"❌ 找不到套件檔案: {package_file}")
        return False
    
    print(f"📦 找到套件檔案: {package_file}")
    
    try:
        # 嘗試使用不同的方法來處理 .zst 檔案
        
        # 方法1: 嘗試直接用 tarfile 處理（可能不支援 zst）
        try:
            print("🔄 嘗試直接解壓縮...")
            with tarfile.open(package_file, 'r') as tar:
                # 列出檔案內容
                members = tar.getnames()
                print(f"📋 套件包含 {len(members)} 個檔案")
                
                # 尋找 mkimage.exe
                mkimage_member = None
                for member in members:
                    if 'mkimage.exe' in member:
                        mkimage_member = member
                        print(f"✅ 找到 mkimage.exe: {member}")
                        break
                
                if mkimage_member:
                    # 提取 mkimage.exe
                    tar.extract(mkimage_member)
                    
                    # 移動到當前目錄
                    extracted_path = Path(mkimage_member)
                    if extracted_path.exists():
                        shutil.move(str(extracted_path), "mkimage.exe")
                        print("✅ mkimage.exe 提取成功!")
                        
                        # 清理臨時目錄
                        if extracted_path.parent.exists() and extracted_path.parent != Path("."):
                            shutil.rmtree(extracted_path.parent)
                        
                        return True
                else:
                    print("❌ 套件中找不到 mkimage.exe")
                    return False
                    
        except Exception as e:
            print(f"❌ 直接解壓縮失敗: {e}")
            print("💡 這可能是因為 Python 不支援 .zst 格式")
            return False
            
    except Exception as e:
        print(f"❌ 處理套件時發生錯誤: {e}")
        return False

def check_mkimage():
    """檢查 mkimage.exe 是否可用"""
    mkimage_path = Path("mkimage.exe")
    if mkimage_path.exists():
        size = mkimage_path.stat().st_size
        print(f"📊 mkimage.exe 大小: {size:,} bytes")
        return True
    return False

if __name__ == "__main__":
    print("=" * 50)
    print("🔧 MSYS2 mkimage.exe 提取工具")
    print("=" * 50)
    
    if extract_mkimage():
        if check_mkimage():
            print("\n🎉 mkimage.exe 準備完成!")
        else:
            print("\n❌ mkimage.exe 檢查失敗")
    else:
        print("\n💥 提取失敗!")
        print("\n💡 替代方案:")
        print("1. 手動安裝 MSYS2 並執行: pacman -S u-boot-tools")
        print("2. 從 C:\\msys64\\usr\\bin\\mkimage.exe 複製檔案")
        print("3. 使用 7-Zip 手動解壓縮套件檔案")
    
    input("\n按 Enter 鍵結束...")
