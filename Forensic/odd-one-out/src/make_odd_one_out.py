#!/usr/bin/env python3
"""
Build the "Odd One Out" forensics challenge (Cyberfest CTF, FOR-01).

What it does:
  1. Picks one photo from the decoy folder as the target.
  2. Draws the first half of the flag and a nudge onto it.
  3. (Optional) runs pngquant on the target so its size matches the decoys.
  4. Stores the second half of the flag as a compressed PNG comment (zTXt chunk).
  5. Breaks the target's 8-byte PNG signature (default 89 00 00 00 0D 00 00 0A).
  6. Spreads all photos across a nested folder tree with IMG_xxxx.png names.
  7. Gives every file and folder the same timestamp.
  8. Zips it (no .DS_Store, no __MACOSX) and runs shortcut checks.

Usage (from ~/Cyberfest/forensics1):
  python3 make_odd_one_out.py --src png --part1 "CTF{f1x3d_th3_" --part2 "h34d3r_n0w_l00k_cl0s3r}"

Needs: Pillow (pip3 install pillow) and exiftool (brew install exiftool).
Optional: pngquant (brew install pngquant), then add --pngquant.
"""
import argparse
import os
import random
import shutil
import subprocess
import sys
import time
import struct
import zipfile
import zlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

PNG_SIG = b"\x89PNG\r\n\x1a\n"

FOLDERS = [
    "Camera Roll/2023/March",
    "Camera Roll/2023/August/Weekend",
    "Camera Roll/2024/January",
    "Camera Roll/2024/June/Trip/Day1",
    "Camera Roll/2024/June/Trip/Day2",
    "Camera Roll/2024/June/Trip/Day3/Evening",
    "Camera Roll/2025/Random",
    "Pets/Cats",
    "Pets/Cats/Sleeping",
    "Pets/Dogs",
    "Pets/Dogs/Park/Old",
    "Backup/old/misc",
    "Backup/old/misc/unsorted",
    "Backup/phone/DCIM/100APPLE",
    "Backup/phone/DCIM/101APPLE",
    "Shared/From Friends/Group Chat",
    "Shared/From Friends/Group Chat/Saved",
    "Downloads/new folder",
    "Downloads/new folder/new folder (2)",
    "Wallpapers",
]

FONT_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
    "/Library/Fonts/Arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]


def load_font(size):
    for path in FONT_CANDIDATES:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass
    return ImageFont.load_default(size=size)


def fit_font(draw, text, max_width, start):
    size = start
    while size > 10:
        font = load_font(size)
        if draw.textlength(text, font=font) <= max_width:
            return font
        size -= 2
    return load_font(10)


def draw_flag(src, dst, part1, nudge):
    img = Image.open(src).convert("RGB")
    w, h = img.size
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    band_h = int(h * 0.28)
    od.rectangle([0, h - band_h, w, h], fill=(0, 0, 0, 170))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")

    d = ImageDraw.Draw(img)
    margin = int(w * 0.05)
    f1 = fit_font(d, part1, w - 2 * margin, int(h * 0.09))
    f2 = fit_font(d, nudge, w - 2 * margin, int(h * 0.055))
    y1 = h - band_h + int(band_h * 0.15)
    y2 = y1 + int(band_h * 0.48)
    d.text((margin, y1), part1, font=f1, fill=(255, 255, 255))
    d.text((margin, y2), nudge, font=f2, fill=(255, 220, 120))
    img.save(dst, "PNG")


def add_ztxt_comment(path, text):
    """Insert a compressed PNG text chunk (zTXt) named Comment just before IEND."""
    data = Path(path).read_bytes()
    body = b"Comment\x00\x00" + zlib.compress(text.encode("latin-1"), 9)
    chunk = struct.pack(">I", len(body)) + b"zTXt" + body
    chunk += struct.pack(">I", zlib.crc32(b"zTXt" + body) & 0xFFFFFFFF)
    iend = data.rfind(b"IEND") - 4
    Path(path).write_bytes(data[:iend] + chunk + data[iend:])


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"Command failed: {' '.join(cmd)}\n{r.stderr.strip()}")
    return r.stdout


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", default="png", help="folder of decoy PNGs (default: png)")
    ap.add_argument("--part1", required=True, help="first half of the flag, drawn on the image")
    ap.add_argument("--part2", required=True, help="second half of the flag, stored in the comment")
    ap.add_argument("--nudge", default="the rest? check my details", help="hint text under the flag")
    ap.add_argument("--out", default="build", help="output folder (default: build)")
    ap.add_argument("--zip", default="odd_one_out.zip", help="zip file name")
    ap.add_argument("--date", default="2025-03-14 10:00", help="timestamp for every file")
    ap.add_argument("--seed", type=int, default=None, help="random seed, to rebuild the same layout")
    ap.add_argument("--broken-sig", default="890000000D00000A",
                    help="8 bytes (16 hex digits) written over the PNG signature (default: 89 00 00 00 0D 00 00 0A)")
    ap.add_argument("--pngquant", action="store_true", help="compress the target with pngquant")
    args = ap.parse_args()

    if shutil.which("exiftool") is None:
        sys.exit("exiftool not found. Install it with: brew install exiftool")
    if args.pngquant and shutil.which("pngquant") is None:
        sys.exit("pngquant not found. Install it with: brew install pngquant, or drop --pngquant")

    try:
        if len(bytes.fromhex(args.broken_sig)) != 8:
            raise ValueError
    except ValueError:
        sys.exit("--broken-sig must be exactly 16 hex digits, e.g. 890000000D00000A")
    if bytes.fromhex(args.broken_sig) == PNG_SIG:
        sys.exit("--broken-sig is the real PNG signature, so nothing would be broken.")

    rng = random.Random(args.seed)
    src = Path(args.src)
    photos = sorted(p for p in src.glob("*.png") if not p.name.startswith("."))
    if len(photos) < 20:
        sys.exit(f"Only {len(photos)} PNGs found in {src}/. Expected about 150.")
    for p in photos:
        with open(p, "rb") as f:
            if f.read(8) != PNG_SIG:
                sys.exit(f"{p} is not a valid PNG. Remove or replace it first.")

    out = Path(args.out)
    if out.exists():
        shutil.rmtree(out)
    work = out / "work"
    root = out / "photos"
    work.mkdir(parents=True)
    root.mkdir()

    # 1-2. Target with the first half drawn on it
    target_src = rng.choice(photos)
    decoys = [p for p in photos if p != target_src]
    target = work / "target.png"
    draw_flag(target_src, target, args.part1, args.nudge)

    # 3. Optional pngquant so the size matches compressed decoys
    if args.pngquant:
        run(["pngquant", "--force", "--ext", ".png", "--quality", "60-80", str(target)])

    # 4. Second half as a compressed comment
    add_ztxt_comment(target, args.part2)
    comment = run(["exiftool", "-s3", "-Comment", str(target)]).strip()
    if comment != args.part2:
        sys.exit(f"Comment check failed: exiftool read back {comment!r}")
    if args.part2.encode() in target.read_bytes():
        sys.exit("The second half is stored as plain text. Something went wrong with the comment.")

    # 5. Break the signature
    data = bytearray(target.read_bytes())
    data[:8] = bytes.fromhex(args.broken_sig)
    target.write_bytes(bytes(data))

    # 6. Folder tree and names
    for folder in FOLDERS:
        (root / folder).mkdir(parents=True, exist_ok=True)
    numbers = rng.sample(range(1000, 9999), len(decoys) + 1)
    target_folder = rng.choice(FOLDERS)
    target_name = f"IMG_{numbers[0]}.png"
    shutil.copy2(target, root / target_folder / target_name)
    for p, n in zip(decoys, numbers[1:]):
        shutil.copy2(p, root / rng.choice(FOLDERS) / f"IMG_{n}.png")

    # 7. Same timestamp everywhere
    ts = time.mktime(time.strptime(args.date, "%Y-%m-%d %H:%M"))
    for dirpath, dirnames, filenames in os.walk(root, topdown=False):
        for name in filenames:
            os.utime(Path(dirpath) / name, (ts, ts))
        os.utime(dirpath, (ts, ts))

    # 8. Zip with fixed dates, no Mac junk
    zip_path = out / args.zip
    date_tuple = time.localtime(ts)[:6]
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for dirpath, dirnames, filenames in sorted(os.walk(root)):
            dirnames.sort()
            rel_dir = Path(dirpath).relative_to(out)
            zi = zipfile.ZipInfo(str(rel_dir) + "/", date_time=date_tuple)
            zi.external_attr = 0o40755 << 16
            z.writestr(zi, "")
            for name in sorted(filenames):
                if name == ".DS_Store" or name.startswith("._"):
                    continue
                fp = Path(dirpath) / name
                zi = zipfile.ZipInfo(str(fp.relative_to(out)), date_time=date_tuple)
                zi.compress_type = zipfile.ZIP_DEFLATED
                zi.external_attr = 0o100644 << 16
                z.writestr(zi, fp.read_bytes())

    # Shortcut checks
    print("\nShortcut checks")
    sizes = [p.stat().st_size for p in root.rglob("*.png")]
    tsize = (root / target_folder / target_name).stat().st_size
    smin, smax = min(sizes), max(sizes)
    rank = sorted(sizes).index(tsize) + 1
    print(f"  Target size {tsize/1024:.0f} KB, decoys {smin/1024:.0f}-{smax/1024:.0f} KB (target is #{rank} of {len(sizes)} by size)")
    if rank in (1, len(sizes)):
        print("  WARNING: the target is the smallest or largest file. Rebuild with another --seed, or use --pngquant.")
    leaks = []
    for p in root.rglob("*"):
        if p.is_file():
            b = p.read_bytes()
            for part in (args.part1, args.part2):
                if part.encode() in b:
                    leaks.append((p, part))
    print("  Flag text readable in any file:", "NONE (good)" if not leaks else leaks)
    print(f"  Files: {len(sizes)}, folders: {len(FOLDERS)}")
    print(f"  Zip size: {zip_path.stat().st_size/1024/1024:.1f} MB")

    print("\nAnswer key (keep this private)")
    print(f"  Target: photos/{target_folder}/{target_name}")
    print(f"  Made from: {target_src.name}")
    print(f"  Flag: {args.part1}{args.part2}")
    print(f"\nZip ready: {zip_path}")
    shutil.rmtree(work)


if __name__ == "__main__":
    main()
