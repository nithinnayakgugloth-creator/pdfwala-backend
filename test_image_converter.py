
from io import BytesIO
from PIL import Image
from utils.image_processor import convert_image

# Create test image with transparency
original = Image.new("RGBA", (400, 300), (255, 0, 0, 255))
original.putpixel((0, 0), (0, 0, 255, 0))

buffer = BytesIO()
original.save(buffer, format="PNG")
buffer.seek(0)

# Test PNG to JPEG
jpeg_bytes = convert_image(buffer, "JPEG")

jpeg_image = Image.open(BytesIO(jpeg_bytes))
assert jpeg_image.format == "JPEG"
assert jpeg_image.size == (400, 300)
assert jpeg_image.mode == "RGB"

# Test PNG to PNG
buffer.seek(0)
png_bytes = convert_image(buffer, "PNG")

png_image = Image.open(BytesIO(png_bytes))
assert png_image.format == "PNG"
assert png_image.size == (400, 300)

# Test JPG alias
buffer.seek(0)
jpg_bytes = convert_image(buffer, "JPG")

assert Image.open(BytesIO(jpg_bytes)).format == "JPEG"

print("PNG to JPEG: PASSED")
print("PNG to PNG: PASSED")
print("JPG alias: PASSED")
print("Image Converter: ALL TESTS PASSED")
