# Cat Meme & NFT Creator 🐱

Buat meme kucing dan siapkan koleksi NFT art kucing prosedural —
siap diminting manual di OpenSea. **Tool ini hanya menyiapkan file
(gambar + metadata). Tidak pernah mint, sign, atau mengeluarkan uang.**

Create cat memes and prepare a procedural cat NFT collection, ready to
mint manually on OpenSea. This tool only prepares files — it never
mints, signs, or spends anything.

## Install

```bash
pip install -r requirements.txt
```

## Penggunaan

```bash
# 1. Meme: ambil kucing acak dari CATAAS + teks atas/bawah
python -m catnft meme --top "KETIKA WIFI MATI" --bottom "PAS LAGI NGEJAR MINT" --out-dir out

# 1b. Meme dengan teks dari CATAAS (/cat/says)
python -m catnft meme --text "meow" --top "ATAS" --bottom "BAWAH"

# 2. Caption: tambah satu baris caption di bawah gambar
python -m catnft caption foto-kucing.png "Bukan financial advice. Saya cuma kucing." --out out/caption.png

# 3. Koleksi NFT: 5 item art kucing prosedural + metadata ERC-721
python -m catnft nft --count 5 --seed 42 --out-dir out/collection
#    -> out/collection/images/cat-meme-N.png
#    -> out/collection/metadata/N.json
#    -> out/collection/collection.json

# 4. Cek kesehatan
python -m catnft doctor
```

`templates.json` berisi 10 caption meme siap pakai (Indonesia + Inggris).

## Cara minting (manual, di luar tool ini)

1. Upload gambar `images/` ke IPFS (misalnya via Pinata) dan ganti
   field `image` di metadata dengan `ipfs://...` kalau mau.
2. Upload folder `metadata/` ke IPFS, lalu buat koleksi di
   [OpenSea Studio](https://opensea.io) dan arahkan ke URI tersebut.
3. Mint dari wallet kamu sendiri (contoh: `0xbb7a…1826`, profil
   OpenSea `defisniper`). Jangan pernah memberikan seed phrase /
   private key ke tool apa pun — termasuk tool ini.

## Yang TIDAK dilakukan tool ini

- Tidak mint, tidak sign transaksi, tidak mengeluarkan uang.
- Tidak mengunggah wallet key / seed phrase ke mana pun.
- Tidak menghubungi blockchain — semua kerja dilakukan lokal,
  kecuali mengunduh gambar kucing dari CATAAS.

## Pemilik / Owner

Dibuat oleh pemilik wallet publik `0xbb7ae3f19aafe374eecedec0d65611d445921826` (wallet mint NFT, profil OpenSea `defisniper`). Wallet ini tercatat sebagai `creator` di metadata NFT yang dihasilkan tool ini (`catnft/nft.py`).

## Lisensi

MIT — lihat `LICENSE`.
