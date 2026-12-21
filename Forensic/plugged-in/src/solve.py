#!/usr/bin/env python3
"""Solver for Plugged In (FOR-02). Usage: python3 solve.py ../dist/plugged_in.zip

Reads the usbmon pcap directly (no Wireshark needed), keeps the keyboard's
8-byte interrupt completions and decodes them with the USB HID usage table."""
import collections, struct, sys, zipfile

z = zipfile.ZipFile(sys.argv[1] if len(sys.argv) > 1 else "../dist/plugged_in.zip")
pcap = z.read([n for n in z.namelist() if n.endswith(".pcap")][0])

reports = collections.defaultdict(list)          # device number -> list of data
off = 24
while off < len(pcap):
    _, _, incl, _ = struct.unpack("<IIII", pcap[off:off + 16])
    pkt = pcap[off + 16:off + 16 + incl]
    off += 16 + incl
    urb_type, dev, data_len = chr(pkt[8]), pkt[11], struct.unpack("<I", pkt[36:40])[0]
    if urb_type == "C" and data_len == 8:
        reports[dev].append(pkt[64:72])

# The keyboard is the device whose reports are mostly zeros with one key byte
kbd = max(reports, key=lambda d: sum(r[3:] == b"\0" * 5 and r[1] == 0 for r in reports[d]) / len(reports[d]))
print("Devices:", {d: len(r) for d, r in reports.items()}, "-> keyboard is device", kbd)

norm = {i + 0x04: c for i, c in enumerate("abcdefghijklmnopqrstuvwxyz")}
shft = {i + 0x04: c for i, c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ")}
for i, (a, b) in enumerate(zip("1234567890", "!@#$%^&*()")):
    norm[0x1E + i], shft[0x1E + i] = a, b
for k, (a, b) in {0x2C: (" ", " "), 0x2D: ("-", "_"), 0x2E: ("=", "+"), 0x2F: ("[", "{"), 0x30: ("]", "}"),
                  0x33: (";", ":"), 0x34: ("'", '"'), 0x36: (",", "<"), 0x37: (".", ">"), 0x38: ("/", "?")}.items():
    norm[k], shft[k] = a, b

out = []
for r in reports[kbd]:
    mod, key = r[0], r[2]
    if key == 0:
        continue
    if key == 0x28:
        out.append("\n")
    elif key == 0x2A:
        if out:
            out.pop()
    elif key in norm:
        out.append(shft[key] if mod & 0x22 else norm[key])
print("".join(out))
