# Odd One Out (FOR-01)

**Category:** Forensics
**Difficulty:** Easy
**Author:** Ooi
**Tester:**

## Description (shown on CTFd)

> Lots of folders. Lots of photos. One impostor.

## Files given

- `dist/odd_one_out.zip` (about 46 MB)

## Hints

1. There are too many files to check by hand. Is there a command that tells you what a file really is?
2. Every file type starts with its own "magic bytes". What should a PNG start with?
3. Windows "Properties" won't show everything. Try `exiftool` or an online metadata viewer.

## Concept taught

File signatures (magic bytes) and image metadata.
