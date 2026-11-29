"""Generator meme kucing dengan Pillow.

Teks atas/bawah klasik (putih, tebal, outline hitam) dan caption bawah.
Ukuran font otomatis mengecil sampai teks muat di lebar gambar.
"""

from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# Font tebal yang umum ada di Linux; kalau tidak ketemu, pakai font
# default PIL (bitmap, kecil tapi selalu tersedia).
_FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
]


def _load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in _FONT_CANDIDATES:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def _fit_font(draw: ImageDraw.ImageDraw, text: str, max_width: int,
              start_size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Kecilkan font sampai teks muat di ``max_width``."""
    size = start_size
    while size > 10:
        font = _load_font(size)
        bbox = draw.textbbox((0, 0), text, font=font)
        if bbox[2] - bbox[0] <= max_width:
            return font
        size -= 4
    return _load_font(10)


def _draw_outlined(draw: ImageDraw.ImageDraw, xy: tuple[int, int],
                   text: str, font, fill=(255, 255, 255),
                   outline=(0, 0, 0), width: int = 3) -> None:
    draw.text(xy, text, font=font, fill=fill, stroke_width=width,
              stroke_fill=outline, anchor="ma")


def _load_image(image_path: str | os.PathLike) -> Image.Image:
    image = Image.open(image_path).convert("RGB")
    return image


def make_meme(image_path: str | os.PathLike, top: str, bottom: str,
              out_path: str | os.PathLike) -> Path:
    """Buat meme teks atas + teks bawah, simpan sebagai PNG."""
    image = _load_image(image_path)
    draw = ImageDraw.Draw(image)
    width, height = image.size
    margin = max(8, width // 40)
    max_text_width = width - 2 * margin
    start_size = max(20, width // 12)

    if top:
        font = _fit_font(draw, top, max_text_width, start_size)
        _draw_outlined(draw, (width // 2, margin), top.upper(), font)
    if bottom:
        font = _fit_font(draw, bottom, max_text_width, start_size)
        bbox = draw.textbbox((0, 0), bottom.upper(), font=font)
        text_height = bbox[3] - bbox[1]
        _draw_outlined(draw, (width // 2, height - margin - text_height),
                       bottom.upper(), font)

    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    image.save(out, format="PNG")
    return out


def caption(image_path: str | os.PathLike, text: str,
            out_path: str | os.PathLike) -> Path:
    """Tambah satu baris caption di bawah gambar (kanvas diperluas)."""
    image = _load_image(image_path)
    width, height = image.size
    strip_height = max(40, height // 6)
    canvas = Image.new("RGB", (width, height + strip_height), (255, 255, 255))
    canvas.paste(image, (0, 0))
    draw = ImageDraw.Draw(canvas)
    font = _fit_font(draw, text, width - 16, max(18, strip_height // 2))
    bbox = draw.textbbox((0, 0), text, font=font)
    text_height = bbox[3] - bbox[1]
    y = height + (strip_height - text_height) // 2
    draw.text((width // 2, y), text, font=font, fill=(0, 0, 0), anchor="ma")
    out = Path(out_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out, format="PNG")
    return out
