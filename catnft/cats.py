"""Unduh gambar kucing acak dari CATAAS (https://cataas.com, tanpa API key).

Semua unduhan masuk ke direktori output dan TIDAK menimpa file yang
sudah ada kecuali --force dipakai.
"""

from __future__ import annotations

import os
import time
from pathlib import Path
from urllib.parse import quote

import requests

CATAAS_BASE = "https://cataas.com"
DEFAULT_TIMEOUT = 15
MAX_RETRIES = 3


class CatDownloadError(RuntimeError):
    """Gagal mengunduh gambar kucing setelah semua percobaan."""


def _get(url: str, timeout: int = DEFAULT_TIMEOUT) -> bytes:
    """GET dengan retry untuk error jaringan / 5xx."""
    last_error: Exception | None = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            response = requests.get(url, timeout=timeout)
            response.raise_for_status()
            return response.content
        except (requests.RequestException, requests.HTTPError) as exc:
            last_error = exc
            if attempt < MAX_RETRIES:
                time.sleep(1.5 * attempt)
    raise CatDownloadError(
        f"Gagal mengunduh {url} setelah {MAX_RETRIES} percobaan: {last_error}"
    ) from last_error


def _save(data: bytes, out_path: Path, force: bool) -> Path:
    if out_path.exists() and not force:
        raise FileExistsError(
            f"{out_path} sudah ada. Pakai --force untuk menimpa."
        )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(data)
    return out_path


def download_cat(out_dir: str | os.PathLike, force: bool = False) -> Path:
    """Unduh satu gambar kucing acak dari CATAAS ke ``out_dir/cat.jpg``."""
    data = _get(f"{CATAAS_BASE}/cat")
    return _save(data, Path(out_dir) / "cat.jpg", force)


def random_cat_with_text(
    text: str,
    out_dir: str | os.PathLike,
    force: bool = False,
) -> Path:
    """Unduh gambar kucing dengan teks dari endpoint /cat/says/<text>."""
    safe = quote(text, safe="")
    data = _get(f"{CATAAS_BASE}/cat/says/{safe}")
    return _save(data, Path(out_dir) / "cat-says.jpg", force)
