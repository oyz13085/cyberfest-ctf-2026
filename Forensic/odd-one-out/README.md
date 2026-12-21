# Odd One Out (FOR-01) — Solution

**Category:** Forensics
**Difficulty:** Easy
**Author:** Ooi
**Flag:** `CF26{f1x3d_th3_h34d3r_n0w_l00k_cl0s3r}`

> Committee only. Do not share this file with participants.

## Challenge

**Description (as shown on CTFd):**

> Lots of folders. Lots of photos. One impostor.

**Files given:** `odd_one_out.zip`

**Hints (release at set times if players are stuck):**

1. There are too many files to check by hand. Is there a command that tells you what a file really is?
2. Every file type starts with its own "magic bytes". What should a PNG start with?
3. Windows "Properties" won't show everything. Try `exiftool` or an online metadata viewer.

**What it teaches:** file signatures (magic bytes), checking a file's real type instead of trusting its extension, and reading image metadata.

## Hints (released at set times during the CTF)

1. There are too many files to check by hand. Is there a command that tells you what a file really is?
2. Every file type starts with its own "magic bytes". What should a PNG start with?
3. Windows "Properties" won't show everything. Try `exiftool` or an online metadata viewer.

## Solution

### Step 1: Unzip

```
unzip odd_one_out.zip
```

This gives a `photos/` folder with 150 cat and dog photos spread across 37 nested folders. Every file is named `IMG_xxxx.png` and has the same timestamp, so names, dates and sizes don't help.

### Step 2: Find the odd one out

Check what every file really is, and show only the ones that aren't PNGs:

```
find photos -type f -exec file {} \; | grep -v "PNG image"
```

Output:

```
photos/Backup/phone/DCIM/100APPLE/IMG_2033.png: data
```

`file` reads the first bytes of each file rather than trusting the `.png` extension. 149 files are real PNGs. `IMG_2033.png` is reported as `data`, because its signature is broken.

**Other ways to find it:**

- **Thumbnails:** in Windows Explorer or macOS Finder, search `*.png` inside `photos/` and switch to large icons. The target is the only file without a preview.
- **PowerShell:** list files whose first bytes aren't `89 50`:
  ```powershell
  Get-ChildItem -Recurse -File | Where-Object {
    $b = [System.IO.File]::ReadAllBytes($_.FullName)[0..3]
    -not ($b[0] -eq 0x89 -and $b[1] -eq 0x50)
  }
  ```
- **Tools:** `pngcheck -r photos` or `exiftool -r photos` report the target as an error.

### Step 3: Look at the header

Open the file in a hex editor (hexed.it, Hex Fiend, or `xxd`):

```
xxd -l 16 "photos/Backup/phone/DCIM/100APPLE/IMG_2033.png"
```

```
00000000: 8900 0000 0d00 000a 0000 000d 4948 4452  ............IHDR
```

Shown as bytes:

```
89 00 00 00 0D 00 00 0A | 00 00 00 0D 49 48 44 52
                        |             I  H  D  R
```

The `IHDR` chunk right after it shows this is a PNG. The first 8 bytes should be the PNG signature, but most of them have been zeroed out. Only `89`, `0D` and `0A` are left in place.

### Step 4: Fix the signature

Replace the first 8 bytes with the real PNG signature:

```
89 50 4E 47 0D 0A 1A 0A
```

(`89`, then `PNG` in ASCII, then `\r\n`, `\x1a`, `\n`.)

In a hex editor, overwrite the first 8 bytes and save. Or from the terminal:

```
cp "photos/Backup/phone/DCIM/100APPLE/IMG_2033.png" fixed.png
printf '\x89PNG\r\n\x1a\n' | dd of=fixed.png bs=1 count=8 conv=notrunc
file fixed.png
```

```
fixed.png: PNG image data, 500 x 409, 8-bit/color RGB, non-interlaced
```

### Step 5: Open the image

The fixed image shows a pet photo with a dark band at the bottom:

```
CF26{f1x3d_th3_
the rest? check my details
```

This is the first half of the flag. "Check my details" points to the file's metadata.

### Step 6: Read the metadata

```
exiftool fixed.png
```

```
...
Comment                         : h34d3r_n0w_l00k_cl0s3r}
...
```

The second half is stored in the PNG's `Comment` field, in a compressed text chunk (zTXt). That's why `strings` and `grep` can't find it, and why exiftool can't read it until the signature is fixed.

Players without exiftool can upload the fixed image to an online EXIF/metadata viewer. Windows **Properties → Details** does **not** show PNG comments.

### Step 7: Combine

```
CF26{f1x3d_th3_ + h34d3r_n0w_l00k_cl0s3r}
= CF26{f1x3d_th3_h34d3r_n0w_l00k_cl0s3r}
```

## Common mistakes

- **Stopping after the image.** The image only has half the flag. The nudge "check my details" points to the metadata.
- **Running exiftool on the broken file.** It fails with "File format error" until the signature is fixed.
- **Fixing the wrong bytes.** Only the first 8 bytes need changing. Editing anything after them (like `IHDR`) breaks the image.
- **Looking in Windows Properties.** It doesn't show PNG comments. Use exiftool or an online viewer.

## Shortcut checks (done 16 Dec 2026)

- [x] `file` finds exactly one non-PNG file
- [x] `grep -r` and `strings -a` on every file find no part of the flag
- [x] All 150 files share the same timestamp
- [x] Target size is in the middle of the range (#33 of 150), so sorting by size doesn't help
- [x] All names follow `IMG_xxxx.png`
- [x] No `.DS_Store` or `__MACOSX` files in the zip
- [x] exiftool fails on the broken file and reads the comment once it's fixed
- [ ] Playtested by someone other than the author

## Build notes

Built with `make_odd_one_out.py`:

```
cd src && python3 make_odd_one_out.py --src png --part1 "CF26{f1x3d_th3_" --part2 "h34d3r_n0w_l00k_cl0s3r}" --seed <your seed>
```

- 150 decoys picked at random from the Oxford-IIIT Pet Dataset, converted to PNG at 500 px, metadata stripped.
- One photo used as the target: flag text drawn on it, second half added as a compressed `Comment` (zTXt), first 8 bytes replaced with `89 00 00 00 0D 00 00 0A`.
- Running it again with the same `--seed` rebuilds the same layout. Record the seed you used here: ____

## Credit

Decoy photos from the Oxford-IIIT Pet Dataset (Parkhi, Vedaldi, Zisserman and Jawahar, 2012), licensed CC BY-SA 4.0.

## Solver

`src/solve.py` solves it from the player files: `cd src && python3 solve.py ../dist/*.zip`
