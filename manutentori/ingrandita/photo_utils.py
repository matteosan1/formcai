import base64, io

from PIL import Image

def _prepare_image_keep_exif(raw_bytes: bytes, max_side: int = 1600, quality: int = 85) -> tuple[bytes, str, str]:
    with Image.open(io.BytesIO(raw_bytes)) as img:
        exif_bytes = img.info.get("exif")
        exif_obj = img.getexif()

        orientation = exif_obj.get(274)
        if orientation == 3:
            img = img.rotate(180, expand=True)
        elif orientation == 6:
            img = img.rotate(270, expand=True)
        elif orientation == 8:
            img = img.rotate(90, expand=True)

        if orientation in (3, 6, 8) and exif_bytes:
            exif_obj[274] = 1
            exif_bytes = exif_obj.tobytes()

        w, h = img.size
        if max(w, h) > max_side:
            scale = max_side / float(max(w, h))
            img = img.resize((int(w * scale), int(h * scale)), Image.Resampling.LANCZOS)

        if img.mode in ("RGBA", "LA", "P"):
            img = img.convert("RGB")

        out = io.BytesIO()
        save_kwargs = {"format": "JPEG", "quality": quality, "optimize": True}
        if exif_bytes:
            save_kwargs["exif"] = exif_bytes

        img.save(out, **save_kwargs)
        return out.getvalue(), "image/jpeg", "jpg"


def encode_attachments(uploaded_files, compress_images: bool = True) -> list[dict[str, str]]:
    encoded: list[dict[str, str]] = []
    for f in uploaded_files or []:
        raw = f.getvalue()
        mime = f.type or "application/octet-stream"
        filename = f.name

        if compress_images and mime.startswith("image/") and mime != "image/gif":
            try:
                raw, mime, ext = _prepare_image_keep_exif(raw)
                base_name = filename.rsplit(".", 1)[0]
                filename = f"{base_name}.{ext}"
            except Exception:
                pass

        encoded.append({"filename": filename, "mime_type": mime, "content_base64": base64.b64encode(raw).decode("utf-8"),})
    return encoded