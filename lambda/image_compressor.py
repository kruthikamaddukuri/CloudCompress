
from PIL import Image
import os


def compress_image(input_path, output_path, quality=60):
    """Compress an image and save the optimized version."""

    with Image.open(input_path) as image:
        if image.mode not in ("RGB", "L"):
            image = image.convert("RGB")

        image.save(
            output_path,
            format="JPEG",
            quality=quality,
            optimize=True
        )

    original_size = os.path.getsize(input_path)
    compressed_size = os.path.getsize(output_path)

    print(f"Original size: {original_size} bytes")
    print(f"Compressed size: {compressed_size} bytes")

    return original_size, compressed_size
