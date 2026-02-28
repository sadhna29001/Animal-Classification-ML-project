#!/usr/bin/env python3
"""
Convert existing AVIF files to JPG format
"""

import os
from PIL import Image
from pathlib import Path

def convert_avif_to_jpg(directory='uploads/training'):
    """Convert all AVIF files in directory to JPG"""
    converted = 0
    failed = 0
    
    for root, dirs, files in os.walk(directory):
        for filename in files:
            if filename.lower().endswith('.avif'):
                avif_path = os.path.join(root, filename)
                jpg_filename = os.path.splitext(filename)[0] + '.jpg'
                jpg_path = os.path.join(root, jpg_filename)
                
                try:
                    # Try to open and convert
                    img = Image.open(avif_path)
                    img = img.convert('RGB')
                    img.save(jpg_path, 'JPEG', quality=95)
                    
                    # Remove original AVIF file
                    os.remove(avif_path)
                    
                    print(f"✓ Converted: {filename} → {jpg_filename}")
                    converted += 1
                    
                except Exception as e:
                    print(f"✗ Failed: {filename} - {e}")
                    failed += 1
    
    return converted, failed

if __name__ == '__main__':
    print("🔄 Converting AVIF files to JPG...")
    print()
    
    converted, failed = convert_avif_to_jpg()
    
    print()
    print(f"✅ Converted: {converted} files")
    print(f"❌ Failed: {failed} files")
    
    if failed > 0:
        print("\n⚠️  Some files failed to convert.")
        print("You may need to install AVIF support:")
        print("  sudo apt install libavif-dev")
        print("  python3 -m pip install --user pillow-heif")
