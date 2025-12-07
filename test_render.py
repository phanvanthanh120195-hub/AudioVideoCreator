from app import _render_single_clip
import os

image_path = "images/Gemini_Generated_Image_5zi3lh5zi3lh5zi3.png"
output_path = "test_clip.mp4"

if os.path.exists(output_path):
    os.remove(output_path)

print("Testing _render_single_clip...")
try:
    _render_single_clip(
        image=image_path,
        overlay=None,
        duration=5.0,
        out_path=output_path,
        width=1280,
        height=720,
        fps=24,
        seed=42
    )
    print("Success! Clip generated.")
except Exception as e:
    print(f"Failed: {e}")
