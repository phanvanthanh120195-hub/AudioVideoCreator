"""
Test script for motion presets in AudioVideoCreator.
Generates short test clips with different motion presets to verify functionality.
"""

import os
import sys
from pathlib import Path

# Add parent directory to path to import app modules
sys.path.insert(0, str(Path(__file__).parent))

from app import _render_single_clip, list_images, list_overlays

def test_motion_presets():
    """Generate test clips with different motion presets"""
    
    # Configuration
    images_dir = "images"  # Adjust to your images directory
    overlays_dir = "overlays"  # Adjust to your overlays directory
    output_dir = "test_output"
    width = 1280
    height = 720
    fps = 24
    duration = 5.0  # 5 seconds per clip
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Check if images directory exists
    if not os.path.exists(images_dir):
        print(f"Error: Images directory '{images_dir}' not found!")
        print("Please create it and add some images, or update the path in this script.")
        return
    
    # Get images and overlays
    try:
        imgs = list_images(images_dir)
        overlays = list_overlays(overlays_dir) if os.path.exists(overlays_dir) else []
        print(f"Found {len(imgs)} images")
        print(f"Found {len(overlays)} overlays")
    except Exception as e:
        print(f"Error loading images: {e}")
        return
    
    if not imgs:
        print("No images found! Please add images to the images directory.")
        return
    
    # Test different seeds to trigger different presets
    # Seeds are designed to hit different preset types
    test_cases = [
        {"seed": 100, "name": "preset_test_1"},
        {"seed": 200, "name": "preset_test_2"},
        {"seed": 300, "name": "preset_test_3"},
        {"seed": 400, "name": "preset_test_4"},
        {"seed": 500, "name": "preset_test_5"},
        {"seed": 600, "name": "preset_test_6"},
        {"seed": 700, "name": "preset_test_7"},
        {"seed": 800, "name": "preset_test_8"},
    ]
    
    print("\n" + "="*60)
    print("TESTING MOTION PRESETS")
    print("="*60)
    
    for i, test in enumerate(test_cases, 1):
        seed = test["seed"]
        name = test["name"]
        output_path = os.path.join(output_dir, f"{name}.mp4")
        
        print(f"\n[{i}/{len(test_cases)}] Generating: {name} (seed={seed})")
        
        try:
            # Use first image and first overlay (if available)
            image = imgs[0]
            overlay = overlays[0] if overlays else None
            
            # Render clip
            _render_single_clip(
                image=image,
                overlay=overlay,
                duration=duration,
                out_path=output_path,
                width=width,
                height=height,
                fps=fps,
                seed=seed
            )
            
            print(f"  ✓ Generated: {output_path}")
            
        except Exception as e:
            print(f"  ✗ Error: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "="*60)
    print(f"TEST COMPLETE! Check '{output_dir}' directory for results.")
    print("="*60)
    print("\nExpected variety:")
    print("  - Different zoom ranges (1.0-2.8x)")
    print("  - Directional panning (left, right, up, down)")
    print("  - Rotation (±3-5 degrees)")
    print("  - Combined zoom+pan movements")
    print("\nPlay the clips to verify smooth, varied motion!")

if __name__ == "__main__":
    test_motion_presets()
