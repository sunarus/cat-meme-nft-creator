"""Pembuat koleksi NFT art kucing prosedural.

Menggambar wajah kucing dari bentuk-bentuk sederhana (telinga, mata,
kumis) dengan palet trait acak dari RNG yang bisa di-seed, jadi hasilnya
reproducible. Setiap item mendapat metadata JSON gaya ERC-721.

HANYA menyiapkan file gambar + metadata. Tidak mint, tidak sign,
tidak mengeluarkan uang.
"""

from __future__ import annotations

import json
import os
import random
from pathlib import Path

from PIL import Image, ImageDraw

CREATOR = "0xbb7ae3f19aafe374eecedec0d65611d445921826"
COLLECTION_NAME = "Cat Meme"
MAX_COUNT = 50
IMAGE_SIZE = 512

BACKGROUNDS = ["#FFD166", "#8ECAE6", "#FFB4A2", "#B7E4C7", "#E0AAFF",
               "#FDC500", "#90E0EF", "#FF8FA3"]
FUR_COLORS = ["#F4A259", "#E07A5F", "#8D99AE", "#6D6875", "#E9C46A",
              "#FFFFFF", "#2B2D42", "#BC6C25"]
EYE_COLORS = ["#2EC4B6", "#E71D36", "#FF9F1C", "#4361EE", "#7209B7",
              "#06D6A0"]
ACCESSORIES = ["none", "bowtie", "hat", "glasses", "crown", "headphones"]


def _draw_cat_face(draw, size: int, rng: random.Random) -> dict:
    """Gambar satu wajah kucing; kembalikan trait yang dipakai."""
    bg = rng.choice(BACKGROUNDS)
    fur = rng.choice(FUR_COLORS)
    eye_color = rng.choice(EYE_COLORS)
    accessory = rng.choice(ACCESSORIES)

    draw.rectangle([0, 0, size, size], fill=bg)

    cx, cy = size // 2, size // 2 + size // 16
    r = size // 3  # radius kepala

    # Telinga (dua segitiga)
    ear_w = r // 2
    draw.polygon([(cx - r + 10, cy - r // 2),
                  (cx - r - ear_w // 2, cy - r - 20),
                  (cx - r // 2, cy - r + 10)], fill=fur)
    draw.polygon([(cx + r - 10, cy - r // 2),
                  (cx + r + ear_w // 2, cy - r - 20),
                  (cx + r // 2, cy - r + 10)], fill=fur)
    # Telinga dalam (pink)
    draw.polygon([(cx - r + 25, cy - r // 2),
                  (cx - r - 5, cy - r - 5),
                  (cx - r // 2 - 10, cy - r + 20)], fill="#FFB4C8")
    draw.polygon([(cx + r - 25, cy - r // 2),
                  (cx + r + 5, cy - r - 5),
                  (cx + r // 2 + 10, cy - r + 20)], fill="#FFB4C8")

    # Kepala
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fur)

    # Mata
    eye_y = cy - r // 4
    eye_dx = r // 2
    eye_r = max(10, r // 6)
    for sign in (-1, 1):
        ex = cx + sign * eye_dx
        draw.ellipse([ex - eye_r, eye_y - eye_r, ex + eye_r, eye_y + eye_r],
                     fill=eye_color)
        draw.ellipse([ex - eye_r // 2, eye_y - eye_r // 2,
                      ex + eye_r // 3, eye_y + eye_r // 3], fill="white")
        draw.ellipse([ex - eye_r // 3, eye_y - eye_r // 3,
                      ex + eye_r // 3, eye_y + eye_r // 3], fill="black")

    # Hidung + mulut
    nose_y = cy + r // 6
    draw.polygon([(cx - 14, nose_y), (cx + 14, nose_y), (cx, nose_y + 14)],
                 fill="#E07A5F")
    draw.arc([cx - 30, nose_y + 10, cx, nose_y + 40], 0, 180, fill="black",
             width=3)
    draw.arc([cx, nose_y + 10, cx + 30, nose_y + 40], 0, 180, fill="black",
             width=3)

    # Kumis
    for side in (-1, 1):
        for i, dy in enumerate((-10, 8, 26)):
            y = cy + r // 3 + dy
            x0 = cx + side * (r // 2)
            x1 = cx + side * (r + 30)
            draw.line([x0, y, x1, y + (i - 1) * 6], fill="black", width=3)

    # Aksesori
    if accessory == "bowtie":
        by = cy + r - 10
        draw.polygon([(cx, by), (cx - 34, by - 16), (cx - 34, by + 16)],
                     fill="#E71D36")
        draw.polygon([(cx, by), (cx + 34, by - 16), (cx + 34, by + 16)],
                     fill="#E71D36")
        draw.ellipse([cx - 8, by - 8, cx + 8, by + 8], fill="#B5179E")
    elif accessory == "hat":
        draw.polygon([(cx - r // 2, cy - r - 6), (cx + r // 2, cy - r - 6),
                      (cx, cy - r - 90)], fill="#4361EE")
        draw.rectangle([cx - r // 2 - 16, cy - r - 18, cx + r // 2 + 16,
                        cy - r + 2], fill="#3A0CA3")
    elif accessory == "glasses":
        gy = eye_y
        for sign in (-1, 1):
            ex = cx + sign * eye_dx
            draw.ellipse([ex - eye_r - 8, gy - eye_r - 8,
                          ex + eye_r + 8, gy + eye_r + 8],
                         outline="black", width=4)
        draw.line([cx - eye_dx + eye_r, gy, cx + eye_dx - eye_r, gy],
                  fill="black", width=4)
    elif accessory == "crown":
        top = cy - r - 30
        draw.polygon([(cx - 60, top + 30), (cx - 60, top - 10),
                      (cx - 30, top + 10), (cx, top - 25), (cx + 30, top + 10),
                      (cx + 60, top - 10), (cx + 60, top + 30)],
                     fill="#FFD60A")
    elif accessory == "headphones":
        draw.arc([cx - r - 10, cy - r - 20, cx + r + 10, cy + r // 2],
                 180, 360, fill="#2B2D42", width=14)
        draw.rectangle([cx - r - 16, cy - r // 3, cx - r + 6, cy + r // 3],
                       fill="#2B2D42")
        draw.rectangle([cx + r - 6, cy - r // 3, cx + r + 16, cy + r // 3],
                       fill="#2B2D42")

    return {
        "background": bg,
        "fur": fur,
        "eyes": eye_color,
        "accessory": accessory,
    }


def _metadata(token_id: int, traits: dict, image_filename: str) -> dict:
    return {
        "name": f"Cat Meme #{token_id}",
        "description": (
            "Kucing meme prosedural dari koleksi Cat Meme. "
            "Dibuat dengan catnft — siap diminting manual di OpenSea."
        ),
        "image": image_filename,
        "attributes": [
            {"trait_type": "Background", "value": traits["background"]},
            {"trait_type": "Fur", "value": traits["fur"]},
            {"trait_type": "Eyes", "value": traits["eyes"]},
            {"trait_type": "Accessory", "value": traits["accessory"]},
        ],
        "creator": CREATOR,
    }


def build_collection(out_dir: str | os.PathLike, count: int = 5,
                     seed: int | None = None) -> Path:
    """Bangun koleksi ``count`` item; kembalikan path collection.json."""
    if not 1 <= count <= MAX_COUNT:
        raise ValueError(f"count harus 1–{MAX_COUNT}, dapat {count}")
    rng = random.Random(seed)
    out = Path(out_dir)
    images_dir = out / "images"
    meta_dir = out / "metadata"
    images_dir.mkdir(parents=True, exist_ok=True)
    meta_dir.mkdir(parents=True, exist_ok=True)

    items = []
    for token_id in range(1, count + 1):
        image = Image.new("RGB", (IMAGE_SIZE, IMAGE_SIZE), "white")
        draw = ImageDraw.Draw(image)
        traits = _draw_cat_face(draw, IMAGE_SIZE, rng)
        image_filename = f"cat-meme-{token_id}.png"
        image.save(images_dir / image_filename, format="PNG")

        meta = _metadata(token_id, traits, f"images/{image_filename}")
        meta_path = meta_dir / f"{token_id}.json"
        meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
        items.append({"token_id": token_id, "image": f"images/{image_filename}",
                      "metadata": f"metadata/{token_id}.json",
                      "traits": traits})

    manifest = {
        "name": COLLECTION_NAME,
        "description": "Koleksi art kucing meme prosedural (catnft).",
        "creator": CREATOR,
        "count": count,
        "seed": seed,
        "items": items,
    }
    manifest_path = out / "collection.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest_path
