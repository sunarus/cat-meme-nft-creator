"""CLI catnft — meme kucing & pembuat koleksi NFT.

Perintah:
  meme     Ambil kucing acak + teks atas/bawah
  caption  Tambah caption di bawah gambar
  nft      Bangun koleksi art kucing prosedural + metadata ERC-721
  doctor   Cek dependensi & koneksi ke CATAAS

Tidak pernah mint, sign, atau mengeluarkan uang.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import requests

from . import __version__
from .cats import CATAAS_BASE, CatDownloadError, download_cat, random_cat_with_text
from .meme import caption, make_meme
from .nft import build_collection


def _load_templates() -> list[str]:
    templates_path = Path(__file__).resolve().parent.parent / "templates.json"
    try:
        data = json.loads(templates_path.read_text(encoding="utf-8"))
        return [item["text"] for item in data.get("captions", [])]
    except (OSError, ValueError, KeyError):
        return []


def cmd_meme(args: argparse.Namespace) -> int:
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        if args.text:
            src = random_cat_with_text(args.text, out_dir, force=args.force)
        else:
            src = download_cat(out_dir, force=args.force)
    except (CatDownloadError, FileExistsError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    out = make_meme(src, args.top or "", args.bottom or "",
                    out_dir / "meme.png")
    print(f"Meme tersimpan: {out}")
    return 0


def cmd_caption(args: argparse.Namespace) -> int:
    out = caption(args.image, args.text, args.out)
    print(f"Caption tersimpan: {out}")
    return 0


def cmd_nft(args: argparse.Namespace) -> int:
    manifest = build_collection(args.out_dir, count=args.count, seed=args.seed)
    print(f"Koleksi {args.count} item tersimpan di: {args.out_dir}")
    print(f"Manifest: {manifest}")
    return 0


def cmd_doctor(_args: argparse.Namespace) -> int:
    ok = True
    try:
        import PIL
        print(f"Pillow: {PIL.__version__} OK")
    except ImportError:
        print("Pillow: TIDAK TERINSTAL — pip install Pillow")
        ok = False
    try:
        import requests as _requests
        print(f"requests: {_requests.__version__} OK")
    except ImportError:
        print("requests: TIDAK TERINSTAL — pip install requests")
        ok = False
    try:
        response = requests.head(CATAAS_BASE, timeout=10)
        print(f"CATAAS ({CATAAS_BASE}): HTTP {response.status_code} OK")
    except requests.RequestException as exc:
        print(f"CATAAS: tidak terjangkau — {exc}")
        ok = False
    print(f"catnft v{__version__}")
    if ok:
        print("Doctor selesai: semua OK.")
        return 0
    print("Doctor selesai: ada masalah di atas.", file=sys.stderr)
    return 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="catnft", description="Cat Meme & NFT Creator")
    parser.add_argument("--version", action="version",
                        version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_meme = sub.add_parser("meme", help="Ambil kucing + buat meme")
    p_meme.add_argument("--top", default="", help="Teks atas")
    p_meme.add_argument("--bottom", default="", help="Teks bawah")
    p_meme.add_argument("--text", default="",
                        help="Teks via CATAAS /cat/says (ganti gambar)")
    p_meme.add_argument("--out-dir", default="out", help="Direktori output")
    p_meme.add_argument("--force", action="store_true",
                        help="Timpa file yang sudah ada")
    p_meme.set_defaults(func=cmd_meme)

    p_cap = sub.add_parser("caption", help="Tambah caption ke gambar")
    p_cap.add_argument("image", help="Path gambar input")
    p_cap.add_argument("text", help="Teks caption")
    p_cap.add_argument("--out", default="out/caption.png",
                       help="Path output PNG")
    p_cap.set_defaults(func=cmd_caption)

    p_nft = sub.add_parser("nft", help="Bangun koleksi NFT")
    p_nft.add_argument("--count", type=int, default=5,
                       help="Jumlah item (1-50, default 5)")
    p_nft.add_argument("--seed", type=int, default=None,
                       help="Seed RNG (hasil reproducible)")
    p_nft.add_argument("--out-dir", default="out/collection",
                       help="Direktori output")
    p_nft.set_defaults(func=cmd_nft)

    p_doc = sub.add_parser("doctor", help="Cek dependensi & koneksi")
    p_doc.set_defaults(func=cmd_doctor)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
