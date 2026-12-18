import os
from django.conf import settings
from django.core.exceptions import ValidationError


def validate_image_file(file_obj):
    """Validate uploaded image extension, size, and basic integrity via Pillow."""
    if not file_obj:
        return
    ext = os.path.splitext(file_obj.name)[1].lower()
    allowed = getattr(settings, "ALLOWED_IMAGE_EXTENSIONS", {".jpg", ".jpeg", ".png", ".webp"})
    if ext not in allowed:
        raise ValidationError(
            f"Ruxsat etilgan rasm formatlari: {', '.join(sorted(allowed))}"
        )
    max_size = getattr(settings, "MAX_IMAGE_UPLOAD_SIZE", 5 * 1024 * 1024)
    if getattr(file_obj, "size", 0) > max_size:
        raise ValidationError(f"Rasm hajmi {max_size // (1024 * 1024)} MB dan oshmasligi kerak.")
    try:
        from PIL import Image

        pos = file_obj.tell() if hasattr(file_obj, "tell") else None
        img = Image.open(file_obj)
        img.verify()
        if pos is not None:
            file_obj.seek(pos)
    except Exception:
        raise ValidationError("Yuklangan fayl yaroqli rasm emas.")
