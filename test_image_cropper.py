
from io import BytesIO
from PIL import Image
from utils.image_processor import crop_image

# Create a test image: 800 x 600
original = Image.new("RGB", (800, 600), "white")

# Add a red rectangle to verify cropping
for x in range(100, 400):
    for y in range(100, 300):
        original.putpixel((x, y), (255, 0, 0))

buffer = BytesIO()
original.save(buffer, format="PNG")
buffer.seek(0)

# Crop: left=100, top=100, right=400, bottom=300
cropped_bytes = crop_image(
    buffer,
    left=100,
    top=100,
    right=400,
    bottom=300
)

# Verify output
cropped = Image.open(BytesIO(cropped_bytes))

assert cropped.size == (300, 200)
assert cropped.format == "PNG"
assert cropped.getpixel((150, 100)) == (255, 0, 0)

with open("cropped_test.png", "wb") as file:
    file.write(cropped_bytes)

print("Image Cropper: PASSED")
print("Dimensions: PASSED")
print("Pixel verification: PASSED")
