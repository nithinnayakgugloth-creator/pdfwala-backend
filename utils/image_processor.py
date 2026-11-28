
from PIL import Image
from io import BytesIO


SUPPORTED_FORMATS = {
    "JPEG": "JPEG",
    "JPG": "JPEG",
    "PNG": "PNG"
}


def compress_image(
    image_file,
    output_format=None,
    optimize=True
):
    """
    Lossless image optimization for PNG and
    lossless JPEG re-encoding is NOT guaranteed.

    JPEG optimization preserves decoded pixels
    only when no lossy re-encoding is performed.
    """

    image_bytes = image_file.read()

    if not image_bytes:
        raise ValueError("Uploaded image is empty.")

    try:
        image = Image.open(BytesIO(image_bytes))

        if image.format not in ("JPEG", "PNG"):
            raise ValueError(
                "Only JPG, JPEG and PNG are supported."
            )

        image.load()

        original_format = image.format

        if output_format is None:
            output_format = original_format

        output_format = output_format.upper()

        if output_format not in SUPPORTED_FORMATS:
            raise ValueError(
                "Output format must be JPG, JPEG or PNG."
            )

        output_format = SUPPORTED_FORMATS[output_format]

        if output_format == "JPEG":
            if image.mode not in ("RGB", "L"):
                raise ValueError(
                    "JPEG does not support transparency. "
                    "Choose PNG to preserve transparent pixels."
                )

            if original_format == "JPEG":
                # Preserve original JPEG bytes. Re-encoding
                # would potentially reduce image quality.
                return image_bytes

            raise ValueError(
                "Converting PNG to JPEG is lossy. "
                "Use the image converter with an explicit "
                "background and quality setting."
            )

        output = BytesIO()

        image.save(
            output,
            format="PNG",
            optimize=optimize,
            compress_level=9
        )

        result = output.getvalue()
        output.close()
        image.close()

        return result

    except ValueError:
        raise

    except Exception:
        raise ValueError(
            "Unable to compress image. Check the file."
        )


def get_image_info(image_bytes):
    """Return image dimensions and file size."""

    try:
        image = Image.open(BytesIO(image_bytes))

        info = {
            "format": image.format,
            "width": image.width,
            "height": image.height,
            "size_bytes": len(image_bytes)
        }

        image.close()

        return info

    except Exception:
        raise ValueError("Unable to read image information.")

from io import BytesIO
from PIL import Image


def crop_image(image_file, left, top, right, bottom, output_format="PNG"):
    """
    Crop an image using pixel coordinates.

    Coordinates:
        left, top     = top-left corner
        right, bottom = bottom-right corner

    Returns cropped image bytes.
    PNG is the default output to preserve image quality.
    """

    allowed_formats = {"PNG", "JPEG", "WEBP"}

    output_format = output_format.upper()

    if output_format not in allowed_formats:
        raise ValueError("Supported output formats: PNG, JPEG, WEBP")

    try:
        image_file.seek(0)
    except (AttributeError, OSError):
        pass

    try:
        with Image.open(image_file) as image:
            image.load()

            width, height = image.size

            if not all(isinstance(v, int) for v in
                       (left, top, right, bottom)):
                raise ValueError("Crop coordinates must be integers")

            if left < 0 or top < 0:
                raise ValueError("Left and top cannot be negative")

            if right > width or bottom > height:
                raise ValueError("Crop area exceeds image dimensions")

            if left >= right or top >= bottom:
                raise ValueError("Invalid crop area")

            cropped = image.crop((left, top, right, bottom))

            if output_format == "JPEG":
                cropped = cropped.convert("RGB")

            output = BytesIO()

            cropped.save(
                output,
                format=output_format,
                optimize=True
            )

            return output.getvalue()

    except (OSError, Image.DecompressionBombError) as error:
        raise ValueError(f"Unable to crop image: {error}") from error

from io import BytesIO
from PIL import Image


def convert_image(image_file, output_format, quality=95, background_color="white"):
    """
    Convert an image to JPG, JPEG, or PNG.

    Returns converted image bytes.
    """

    output_format = output_format.upper()

    if output_format == "JPG":
        output_format = "JPEG"

    if output_format not in {"JPEG", "PNG"}:
        raise ValueError("Output format must be JPG, JPEG, or PNG")

    if not 1 <= quality <= 100:
        raise ValueError("Quality must be between 1 and 100")

    try:
        image_file.seek(0)
    except (AttributeError, OSError):
        pass

    try:
        with Image.open(image_file) as image:
            image.load()

            if output_format == "JPEG":
                # JPEG does not support transparency.
                if image.mode in ("RGBA", "LA") or (
                    image.mode == "P" and "transparency" in image.info
                ):
                    foreground = image.convert("RGBA")
                    background = Image.new(
                        "RGB", foreground.size, background_color
                    )
                    background.paste(
                        foreground,
                        mask=foreground.getchannel("A")
                    )
                    converted = background
                else:
                    converted = image.convert("RGB")

                save_options = {
                    "format": "JPEG",
                    "quality": quality,
                    "optimize": True
                }

            else:
                converted = image.convert(
                    "RGBA" if image.mode in ("RGBA", "LA") else "RGB"
                )
                save_options = {
                    "format": "PNG",
                    "optimize": True
                }

            output = BytesIO()
            converted.save(output, **save_options)
            return output.getvalue()

    except (OSError, Image.DecompressionBombError) as error:
        raise ValueError(f"Image conversion failed: {error}") from error

from io import BytesIO
from PIL import Image, ImageOps


def create_passport_photo(image_file, dpi=300, background_color="white"):
    """
    Create a 35 x 45 mm passport-size photo.
    Output: JPEG bytes at the requested DPI.
    """

    if not isinstance(dpi, int) or dpi < 72 or dpi > 1200:
        raise ValueError("DPI must be between 72 and 1200")

    try:
        image_file.seek(0)
    except (AttributeError, OSError):
        pass

    try:
        with Image.open(image_file) as source:
            image = ImageOps.exif_transpose(source).convert("RGBA")

            # Place transparent areas on a solid background.
            background = Image.new(
                "RGBA", image.size, background_color
            )
            background.alpha_composite(image)
            image = background.convert("RGB")

            # 35 x 45 mm converted to pixels.
            width = round((35 / 25.4) * dpi)
            height = round((45 / 25.4) * dpi)

            # Center-crop to passport photo aspect ratio.
            photo = ImageOps.fit(
                image,
                (width, height),
                method=Image.Resampling.LANCZOS,
                centering=(0.5, 0.5)
            )

            output = BytesIO()
            photo.save(
                output,
                format="JPEG",
                quality=95,
                optimize=True,
                dpi=(dpi, dpi)
            )

            return output.getvalue()

    except (OSError, Image.DecompressionBombError) as error:
        raise ValueError(f"Passport photo creation failed: {error}") from error


def create_passport_photo_sheet(photo_bytes, dpi=300, copies=25):
    """
    Place passport photos on an A4 JPEG sheet.
    Returns A4 sheet bytes.
    """

    if not isinstance(copies, int) or not 1 <= copies <= 25:
        raise ValueError("Copies must be between 1 and 25")

    if not isinstance(dpi, int) or dpi < 72 or dpi > 1200:
        raise ValueError("DPI must be between 72 and 1200")

    try:
        with Image.open(BytesIO(photo_bytes)) as source:
            photo = source.convert("RGB")

            photo_width = round((35 / 25.4) * dpi)
            photo_height = round((45 / 25.4) * dpi)

            photo = photo.resize(
                (photo_width, photo_height),
                Image.Resampling.LANCZOS
            )

        # A4 dimensions in pixels.
        sheet_width = round((210 / 25.4) * dpi)
        sheet_height = round((297 / 25.4) * dpi)

        sheet = Image.new(
            "RGB",
            (sheet_width, sheet_height),
            "white"
        )

        margin = round((10 / 25.4) * dpi)
        gap = round((3 / 25.4) * dpi)

        columns = (sheet_width - 2 * margin + gap) // (
            photo_width + gap
        )

        rows = (sheet_height - 2 * margin + gap) // (
            photo_height + gap
        )

        if copies > columns * rows:
            raise ValueError("Too many copies for the A4 sheet")

        for index in range(copies):
            row = index // columns
            column = index % columns

            x = margin + column * (photo_width + gap)
            y = margin + row * (photo_height + gap)

            sheet.paste(photo, (x, y))

        output = BytesIO()
        sheet.save(
            output,
            format="JPEG",
            quality=95,
            optimize=True,
            dpi=(dpi, dpi)
        )

        return output.getvalue()

    except (OSError, Image.DecompressionBombError) as error:
        raise ValueError(f"Passport sheet creation failed: {error}") from error
