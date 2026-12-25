"""Builds challenge.zip. Change FLAG, then run: python make.py"""
import base64, io, os, random, struct, zipfile, zlib

FLAG = "CF26{unz1pp3d_l1k3_4n_0n10n}"
LAYERS = 500


def encrypt(data, password):
    """Classic ZipCrypto, which Python can read but cannot write by itself."""
    keys = [0x12345678, 0x23456789, 0x34567890]
    crc1 = lambda old, byte: zlib.crc32(bytes([byte]), old ^ 0xFFFFFFFF) ^ 0xFFFFFFFF

    def update(byte):
        keys[0] = crc1(keys[0], byte)
        keys[1] = ((keys[1] + (keys[0] & 0xFF)) * 134775813 + 1) & 0xFFFFFFFF
        keys[2] = crc1(keys[2], keys[1] >> 24)

    for byte in password.encode():
        update(byte)
    out = bytearray()
    for byte in os.urandom(11) + bytes([zlib.crc32(data) >> 24]) + data:
        t = keys[2] | 2
        out.append(byte ^ ((t * (t ^ 1)) >> 8 & 0xFF))
        update(byte)
    return bytes(out)


def make_zip(entries):
    """entries: list of (name, data, password or None)."""
    body, index = io.BytesIO(), b""
    for name, data, password in entries:
        stored = encrypt(data, password) if password else data
        info = struct.pack("<HHHHHIIIHH", 20, 1 if password else 0, 0, 0, 0x21,
                           zlib.crc32(data), len(stored), len(data), len(name), 0)
        offset = body.tell()
        body.write(b"PK\x03\x04" + info + name.encode() + stored)
        index += (b"PK\x01\x02" + struct.pack("<H", 20) + info
                  + struct.pack("<HHHII", 0, 0, 0, 0, offset) + name.encode())
    end = b"PK\x05\x06" + struct.pack("<HHHHIIH", 0, 0, len(entries), len(entries),
                                      len(index), body.tell(), 0)
    return body.getvalue() + index + end


def question(layer):
    stage = 1 if layer <= 150 else 2 if layer <= 300 else 3
    nums = [random.randint(2, 99) for _ in range(3)]
    a, b, c = [str(n) if stage == 1 else random.choice([str, hex, bin])(n) for n in nums]
    expr = f"{a} {random.choice('+-*')} {b} {random.choice('+-*')} {c}"
    answer = str(eval(expr))
    if stage == 3:
        expr = base64.b64encode(expr.encode()).decode()
    return expr, answer


name, data = "flag.txt", FLAG.encode()
for layer in range(LAYERS, 0, -1):          # build from the inside out
    expr, answer = question(layer)
    data = make_zip([("question.txt", expr.encode(), None), (name, data, answer)])
    name = "next.zip"
open("challenge.zip", "wb").write(data)
print("Created challenge.zip")
