#!/usr/bin/env python3
"""
Quick Sample Image Downloader
Downloads sample animal images for testing the ML system
"""

import os
import urllib.request
from pathlib import Path

# Free sample images from Wikimedia Commons (public domain)
SAMPLE_IMAGES = {
    'dog': [
        'https://upload.wikimedia.org/wikipedia/commons/thumb/3/34/Labrador_on_Quantock_%282307909488%29.jpg/320px-Labrador_on_Quantock_%282307909488%29.jpg',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/2/26/YellowLabradorLooking_new.jpg/320px-YellowLabradorLooking_new.jpg',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/e/e3/Bella%2C_Golden_Retriever.jpg/320px-Bella%2C_Golden_Retriever.jpg',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/6/6e/Golde33443.jpg/320px-Golde33443.jpg',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/f/fb/Welchcorgipembroke.JPG/320px-Welchcorgipembroke.JPG',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/3/38/Adorable-animal-breed-1254140.jpg/320px-Adorable-animal-breed-1254140.jpg',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/1/18/Dog_Breeds.jpg/320px-Dog_Breeds.jpg',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/9/90/Labrador_Retriever_portrait.jpg/320px-Labrador_Retriever_portrait.jpg',
    ],
    'cat': [
        'https://upload.wikimedia.org/wikipedia/commons/thumb/3/3a/Cat03.jpg/320px-Cat03.jpg',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/4/4d/Cat_November_2010-1a.jpg/320px-Cat_November_2010-1a.jpg',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/b/bb/Kittyply_edit1.jpg/320px-Kittyply_edit1.jpg',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/6/68/Orange_tabby_cat_sitting_on_fallen_leaves-Hisashi-01A.jpg/320px-Orange_tabby_cat_sitting_on_fallen_leaves-Hisashi-01A.jpg',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/0/0b/Cat_poster_1.jpg/320px-Cat_poster_1.jpg',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/a/a5/Red_Kitten_01.jpg/320px-Red_Kitten_01.jpg',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/1/15/Cat_August_2010-4.jpg/320px-Cat_August_2010-4.jpg',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/c/c1/Six_weeks_old_cat_%28aka%29.jpg/320px-Six_weeks_old_cat_%28aka%29.jpg',
    ],
    'bird': [
        'https://upload.wikimedia.org/wikipedia/commons/thumb/3/32/Eurasian_blue_tit_Lancashire.jpg/320px-Eurasian_blue_tit_Lancashire.jpg',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/8/81/Eurasian_blue_tit_2.jpg/320px-Eurasian_blue_tit_2.jpg',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/f/ff/Parus_major_3.jpg/320px-Parus_major_3.jpg',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/9/94/Common_house_sparrow.jpg/320px-Common_house_sparrow.jpg',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/b/b5/Eurasian_Blue_Tit_-_a_common_UK_garden_visitor.jpg/320px-Eurasian_Blue_Tit_-_a_common_UK_garden_visitor.jpg',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/5/55/Anas_platyrhynchos_male_female_quadrat.jpg/320px-Anas_platyrhynchos_male_female_quadrat.jpg',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/d/da/2015_Pair_of_Mallard_ducks_in_Prospect_Park_%2816749%29.jpg/320px-2015_Pair_of_Mallard_ducks_in_Prospect_Park_%2816749%29.jpg',
        'https://upload.wikimedia.org/wikipedia/commons/thumb/a/a3/Crowned_crane.jpg/320px-Crowned_crane.jpg',
    ],
}

def download_samples(output_dir='sample_data'):
    """Download sample images for testing"""
    base_path = Path(output_dir)
    base_path.mkdir(exist_ok=True)
    
    print("📥 Downloading sample animal images...")
    print(f"Output directory: {base_path.absolute()}\n")
    
    for animal_class, urls in SAMPLE_IMAGES.items():
        class_path = base_path / animal_class
        class_path.mkdir(exist_ok=True)
        
        print(f"🐾 Downloading {animal_class} images...")
        
        for idx, url in enumerate(urls, 1):
            try:
                filename = f"{animal_class}_{idx}.jpg"
                filepath = class_path / filename
                
                if filepath.exists():
                    print(f"  ✓ {filename} (already exists)")
                    continue
                
                urllib.request.urlretrieve(url, filepath)
                print(f"  ✓ Downloaded {filename}")
                
            except Exception as e:
                print(f"  ✗ Failed to download {filename}: {e}")
        
        print(f"  → Total: {len(list(class_path.glob('*.jpg')))} images\n")
    
    print("✅ Download complete!")
    print(f"\n📁 Images saved in: {base_path.absolute()}")
    print("\n📝 Next steps:")
    print("1. Run the app: python3 app.py")
    print("2. Open browser: http://localhost:5000")
    print("3. Upload images from each folder")
    print("4. Train the model")
    print("5. Test predictions!")

if __name__ == '__main__':
    download_samples()
