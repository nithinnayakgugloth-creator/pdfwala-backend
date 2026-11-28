
from PIL import Image
from io import BytesIO

from utils.image_processor import (
    compress_image,
    get_image_info
)


# Create sample PNG
image = Image.new("RGB", (800, 600), "blue")

buffer = BytesIO()
image.save(buffer, format="PNG")
original = buffer.getvalue()

image.close()
buffer.close()


# Test compression
result = compress_image(
    BytesIO(original)
)

# Verify output
info = get_image_info(result)

assert info["format"] == "PNG"
assert info["width"] == 800
assert info["height"] == 600

# Verify pixel quality
original_image = Image.open(BytesIO(original)).convert("RGB")
compressed_image = Image.open(BytesIO(result)).convert("RGB")

assert list(original_image.getdata()) == list(
    compressed_image.getdata()
)

print("PNG compression: PASSED")
print("Image dimensions: PASSED")
print("Pixel quality preservation: PASSED")

# Save output
with open("compressed_image.png", "wb") as f:
    f.write(result)

original_image.close()
compressed_image.close()

print("\nIMAGE COMPRESSOR TEST PASSED!")
print("Original size:", len(original), "bytes")
print("Compressed size:", len(result), "bytes")
