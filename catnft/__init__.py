"""catnft — Cat Meme & NFT Creator.

Buat meme kucing dan siapkan koleksi NFT art kucing prosedural.
Hanya MENYIAPKAN file (gambar + metadata) — tidak pernah mint, sign,
atau mengeluarkan uang. Minting dilakukan manual oleh pemilik wallet
di OpenSea / marketplace lain.
"""

__version__ = "0.1.0"

from .cats import download_cat, random_cat_with_text
from .meme import caption, make_meme
from .nft import build_collection

__all__ = [
    "__version__",
    "download_cat",
    "random_cat_with_text",
    "make_meme",
    "caption",
    "build_collection",
]
