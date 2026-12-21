#!/usr/bin/env python3
"""Solver for Odd One Out (FOR-01). Usage: python3 solve.py ../dist/odd_one_out.zip"""
import io, struct, sys, zipfile, zlib

PNG_SIG = b"\x89PNG\r\n\x1a\n"
z = zipfile.ZipFile(sys.argv[1] if len(sys.argv) > 1 else "../dist/odd_one_out.zip")

# 1. Find the one file that doesn't start with the PNG signature
odd = [n for n in z.namelist() if not n.endswith("/") and z.read(n)[:8] != PNG_SIG]
print("Odd one out:", odd)
data = bytearray(z.read(odd[0]))
print("First 8 bytes:", data[:8].hex(" "))

# 2. Fix the signature
data[:8] = PNG_SIG
open("fixed.png", "wb").write(data)
print("Wrote fixed.png  -> open it to read the first half of the flag")

# 3. Read the text chunks (the comment holds the second half)
i = 8
while i < len(data):
    length, ctype = struct.unpack(">I4s", data[i:i + 8])
    body = data[i + 8:i + 8 + length]
    if ctype in (b"tEXt", b"zTXt"):
        key, rest = body.split(b"\0", 1)
        text = zlib.decompress(rest[1:]) if ctype == b"zTXt" else rest
        print(f"{key.decode()}: {text.decode()}")
    i += 12 + length
