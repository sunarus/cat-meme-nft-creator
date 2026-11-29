"""Tests for catnft. No network access — HTTP is mocked and test images
are generated with Pillow itself.
"""

import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from PIL import Image

from catnft import __version__, build_collection
from catnft.cats import CatDownloadError, download_cat
from catnft.meme import caption, make_meme
from catnft.nft import MAX_COUNT, _metadata


def make_test_image(path: Path, size=(400, 300), color=(200, 100, 50)):
    image = Image.new("RGB", size, color)
    image.save(path, format="PNG")
    return path


class MemeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.src = make_test_image(self.dir / "cat.png")

    def tearDown(self):
        self.tmp.cleanup()

    def test_meme_keeps_size_and_is_valid_png(self):
        out = make_meme(self.src, "ATAS", "BAWAH", self.dir / "meme.png")
        with Image.open(out) as img:
            self.assertEqual(img.size, (400, 300))
            self.assertEqual(img.format, "PNG")

    def test_meme_long_text_fits_width(self):
        # Teks sangat panjang harus tetap muat (font mengecil), tanpa error.
        out = make_meme(self.src, "KETIKA WIFI MATI PAS LAGI NGEJAR MINT GRATIS SEKALI",
                        "", self.dir / "long.png")
        with Image.open(out) as img:
            self.assertEqual(img.size, (400, 300))

    def test_meme_empty_text_ok(self):
        out = make_meme(self.src, "", "", self.dir / "empty.png")
        self.assertTrue(out.exists())

    def test_caption_extends_canvas(self):
        out = caption(self.src, "halo kucing", self.dir / "cap.png")
        with Image.open(out) as img:
            self.assertEqual(img.size[0], 400)
            self.assertGreater(img.size[1], 300)
            self.assertEqual(img.format, "PNG")


class NftTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_deterministic_with_fixed_seed(self):
        build_collection(self.dir / "a", count=5, seed=42)
        build_collection(self.dir / "b", count=5, seed=42)
        for name in ("collection.json",):
            a = (self.dir / "a" / name).read_bytes()
            b = (self.dir / "b" / name).read_bytes()
            self.assertEqual(a, b, f"{name} berbeda padahal seed sama")
        for i in range(1, 6):
            self.assertEqual(
                (self.dir / "a" / "images" / f"cat-meme-{i}.png").read_bytes(),
                (self.dir / "b" / "images" / f"cat-meme-{i}.png").read_bytes())

    def test_different_seed_differs(self):
        build_collection(self.dir / "a", count=3, seed=1)
        build_collection(self.dir / "b", count=3, seed=2)
        self.assertNotEqual(
            (self.dir / "a" / "collection.json").read_bytes(),
            (self.dir / "b" / "collection.json").read_bytes())

    def test_metadata_schema(self):
        meta = _metadata(7, {"background": "#FFD166", "fur": "#F4A259",
                             "eyes": "#2EC4B6", "accessory": "hat"},
                         "images/cat-meme-7.png")
        self.assertEqual(meta["name"], "Cat Meme #7")
        for key in ("name", "description", "image", "attributes", "creator"):
            self.assertIn(key, meta)
        self.assertEqual(meta["image"], "images/cat-meme-7.png")
        trait_types = [a["trait_type"] for a in meta["attributes"]]
        self.assertEqual(trait_types,
                         ["Background", "Fur", "Eyes", "Accessory"])
        for attr in meta["attributes"]:
            self.assertIn("trait_type", attr)
            self.assertIn("value", attr)

    def test_collection_manifest_count(self):
        manifest_path = build_collection(self.dir / "c", count=4, seed=7)
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["count"], 4)
        self.assertEqual(len(manifest["items"]), 4)
        for item in manifest["items"]:
            self.assertTrue((self.dir / "c" / item["image"]).exists())
            self.assertTrue((self.dir / "c" / item["metadata"]).exists())
            meta = json.loads((self.dir / "c" / item["metadata"])
                              .read_text(encoding="utf-8"))
            self.assertEqual(meta["name"], f"Cat Meme #{item['token_id']}")

    def test_count_bounds(self):
        with self.assertRaises(ValueError):
            build_collection(self.dir / "x", count=0)
        with self.assertRaises(ValueError):
            build_collection(self.dir / "y", count=MAX_COUNT + 1)

    def test_images_are_valid_png(self):
        build_collection(self.dir / "z", count=2, seed=3)
        for i in (1, 2):
            with Image.open(self.dir / "z" / "images" / f"cat-meme-{i}.png") as img:
                self.assertEqual(img.size, (512, 512))
                self.assertEqual(img.format, "PNG")


class CatsTests(unittest.TestCase):
    def test_download_saves_bytes_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake_png = b"\x89PNG\r\n\x1a\nFAKE"
            response = mock.Mock()
            response.content = fake_png
            response.raise_for_status.return_value = None
            with mock.patch("catnft.cats.requests.get",
                            return_value=response) as get:
                out = download_cat(tmp)
                self.assertEqual(out.read_bytes(), fake_png)
                get.assert_called_once()
                with self.assertRaises(FileExistsError):
                    download_cat(tmp)
                out2 = download_cat(tmp, force=True)
                self.assertEqual(out2, out)

    def test_download_network_failure_raises(self):
        import requests
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch("catnft.cats.requests.get",
                            side_effect=requests.ConnectionError("down")):
                with self.assertRaises(CatDownloadError):
                    download_cat(tmp)


class CliTests(unittest.TestCase):
    def test_parser_nft_args(self):
        from catnft.__main__ import build_parser
        args = build_parser().parse_args(
            ["nft", "--count", "3", "--seed", "9", "--out-dir", "out/x"])
        self.assertEqual(args.count, 3)
        self.assertEqual(args.seed, 9)
        self.assertEqual(args.out_dir, "out/x")

    def test_parser_meme_args(self):
        from catnft.__main__ import build_parser
        args = build_parser().parse_args(
            ["meme", "--top", "A", "--bottom", "B", "--force"])
        self.assertEqual(args.top, "A")
        self.assertTrue(args.force)

    def test_version(self):
        self.assertEqual(__version__, "0.1.0")

    def test_templates_json_valid(self):
        templates = json.loads(
            (Path(__file__).resolve().parent.parent / "templates.json")
            .read_text(encoding="utf-8"))
        captions = templates["captions"]
        self.assertEqual(len(captions), 10)
        for item in captions:
            self.assertIn("lang", item)
            self.assertIn("text", item)
            self.assertTrue(item["text"].strip())


if __name__ == "__main__":
    unittest.main()
