
from io import BytesIO
from PIL import Image
from utils.image_processor import (
    create_passport_photo,
    create_passport_photo_sheet
)

# Create a sample portrait image.
sample = Image.new("RGB", (800, 1000), "lightblue")

buffer = BytesIO()
sample.save(buffer, format="JPEG")
buffer.seek(0)

# Test individual passport photo.
photo_bytes = create_passport_photo(buffer)

photo = Image.open(BytesIO(photo_bytes))

assert photo.format == "JPEG"
assert photo.size == (413, 531)

# Test A4 sheet with 6 copies.
sheet_bytes = create_passport_photo_sheet(
    photo_bytes,
    copies=6
)

sheet = Image.open(BytesIO(sheet_bytes))

assert sheet.format == "JPEG"
assert sheet.size == (2480, 3508)

with open("passport_photo.jpg", "wb") as file:
    file.write(photo_bytes)

with open("passport_photo_sheet.jpg", "wb") as file:
    file.write(sheet_bytes)

print("Passport photo dimensions: PASSED")
print("A4 sheet generation: PASSED")
print("Passport Photo Maker: ALL TESTS PASSED")
