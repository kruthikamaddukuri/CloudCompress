
import importlib.util
import os

spec = importlib.util.spec_from_file_location(
    "image_compressor",
    "lambda/image_compressor.py"
)

module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

input_path = "tests/sample_images/sample.jpg"
output_path = "tests/compressed_images/compressed_sample.jpg"

module.compress_image(input_path, output_path)

print("Image compression test completed!")

assert os.path.exists(output_path)
