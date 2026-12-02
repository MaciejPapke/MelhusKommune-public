"""Test script to verify date filtering logic for 2024 vs 2025+ images"""

from datetime import datetime
from pathlib import Path

def test_date_filtering():
    """Test the date filtering logic used in the main script"""
    
    # Test filenames with different dates
    test_filenames = [
        "2024-01-15_test_image.jpg",
        "2024-12-31_another_image.jpg", 
        "2025-01-01_new_year_image.jpg",
        "2025-06-15_summer_image.jpg",
        "2026-03-20_future_image.jpg",
        "invalid_filename.jpg",  # Should be skipped
        "2023-12-31_old_image.jpg"  # Should be skipped
    ]
    
    print("Testing date filtering logic:")
    print("=" * 50)
    
    filtered_images = []
    skipped_2024 = []
    skipped_invalid = []
    
    for filename in test_filenames:
        try:
            # Extract date from filename (assuming format: YYYY-MM-DD_filename.ext)
            date_str = filename.split('_')[0]
            image_date = datetime.strptime(date_str, '%Y-%m-%d')
            
            # Skip 2024 images
            if image_date.year == 2024:
                skipped_2024.append(filename)
                print(f'✓ Skipping 2024 image: {filename}')
                continue
                
            # Include 2025+ images
            if image_date.year >= 2025:
                filtered_images.append(filename)
                print(f'✓ Including 2025+ image: {filename} (from {image_date.year})')
            else:
                skipped_invalid.append(filename)
                print(f'✗ Skipping old image: {filename} (from {image_date.year})')
                
        except (ValueError, IndexError):
            # If we can't parse the date, skip the image
            skipped_invalid.append(filename)
            print(f'✗ Could not parse date from filename: {filename}, skipping')
            continue
    
    print("\n" + "=" * 50)
    print("SUMMARY:")
    print(f"✓ 2025+ images to process: {len(filtered_images)}")
    print(f"✗ 2024 images skipped: {len(skipped_2024)}")
    print(f"✗ Invalid/old images skipped: {len(skipped_invalid)}")
    
    if filtered_images:
        print("\n2025+ images that will be processed:")
        for img in filtered_images:
            print(f"  - {img}")
    
    if skipped_2024:
        print("\n2024 images that will be skipped:")
        for img in skipped_2024:
            print(f"  - {img}")

if __name__ == "__main__":
    test_date_filtering() 