#!/usr/bin/env python3
"""
Build the "Plugged In" forensics challenge (Cyberfest CTF, FOR-02).

Writes a Linux usbmon capture (pcap, link type 220 USB_LINUX_MMAPPED) of a USB
keyboard and a USB mouse on the same bus. The keyboard types a script that
includes Shift, Enter, a Windows-key press and Backspaces; the mouse moves and
clicks in between, so players have to pick the right device.

Players: filter the keyboard's interrupt-IN completions, pull the 8-byte HID
reports (usb.capdata), map key codes with the USB HID usage table, apply Shift
and Backspace.

Usage:
  python3 make_plugged_in.py --seed 1
  python3 make_plugged_in.py --script my_typing.txt --seed 1

The typing script is plain text where [ENTER], [BACKSPACE], [TAB] and [GUI]
are special keys. Only the Python standard library is needed.
"""
import argparse
import random
import re
import struct
import sys
import zipfile
from pathlib import Path

DEFAULT_SCRIPT = (
    "[GUI]notepad[ENTER]"
    "flag for this challenge is[ENTER]"
    "CF26{k3ystr0kes[BACKSPACE][BACKSPACE]3s_d0nt_l13}[ENTER]"
)

# USB HID usage table (keyboard page): char -> (keycode, needs_shift)
KEYMAP = {}
for i, c in enumerate("abcdefghijklmnopqrstuvwxyz"):
    KEYMAP[c] = (0x04 + i, False)
    KEYMAP[c.upper()] = (0x04 + i, True)
for i, (c, s) in enumerate(zip("1234567890", "!@#$%^&*()")):
    KEYMAP[c] = (0x1E + i, False)
    KEYMAP[s] = (0x1E + i, True)
for code, (c, s) in {0x2C: (" ", None), 0x2D: ("-", "_"), 0x2E: ("=", "+"), 0x2F: ("[", "{"),
                     0x30: ("]", "}"), 0x31: ("\\", "|"), 0x33: (";", ":"), 0x34: ("'", '"'),
                     0x35: ("`", "~"), 0x36: (",", "<"), 0x37: (".", ">"), 0x38: ("/", "?")}.items():
    KEYMAP[c] = (code, False)
    if s:
        KEYMAP[s] = (code, True)
SPECIAL = {"ENTER": 0x28, "BACKSPACE": 0x2A, "TAB": 0x2B}

BUS = 1
KBD_DEV = 3
MOUSE_DEV = 4
EP_IN = 0x81
LINKTYPE_USB_LINUX_MMAPPED = 220


class Capture:
    def __init__(self, t0):
        self.records = []
        self.urb = 0xFFFF8A0D1C3E0000
        self.t = t0

    def _hdr(self, urb_id, typ, dev, ts, status, urb_len, data_len, data_flag):
        sec = int(ts)
        usec = int(round((ts - sec) * 1_000_000))
        if usec >= 1_000_000:
            sec, usec = sec + 1, usec - 1_000_000
        h = struct.pack(
            "<QBBBBHbbqiiII8siiII",
            urb_id, ord(typ), 1, EP_IN, dev, BUS,
            ord("-"), data_flag,
            sec, usec, status, urb_len, data_len,
            b"\x00" * 8, 8 if dev == KBD_DEV else 1, 0, 0x200, 0,
        )
        assert len(h) == 64
        return sec, usec, h

    def interrupt(self, dev, data, ts):
        """Completion carrying data, then the host's next submit."""
        sec, usec, h = self._hdr(self.urb_for(dev), "C", dev, ts, 0, len(data), len(data), 0)
        self.records.append((ts, sec, usec, h + data))
        ts2 = ts + 0.000012
        sec, usec, h = self._hdr(self.urb_for(dev), "S", dev, ts2, -115, len(data), 0, ord("<"))
        self.records.append((ts2, sec, usec, h))

    def urb_for(self, dev):
        return self.urb + (0x100 if dev == KBD_DEV else 0x200)

    def write(self, path):
        self.records.sort(key=lambda r: r[0])
        with open(path, "wb") as f:
            f.write(struct.pack("<IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, 262144, LINKTYPE_USB_LINUX_MMAPPED))
            for _, sec, usec, pkt in self.records:
                f.write(struct.pack("<IIII", sec, usec, len(pkt), len(pkt)))
                f.write(pkt)


def kbd_report(mod, key):
    return bytes([mod, 0, key, 0, 0, 0, 0, 0])


def tokenize(script):
    for m in re.finditer(r"\[(ENTER|BACKSPACE|TAB|GUI)\]|(.)", script, re.S):
        if m.group(1):
            yield ("special", m.group(1))
        else:
            ch = m.group(2)
            if ch == "\n":
                continue
            if ch not in KEYMAP:
                sys.exit(f"Character {ch!r} is not in the keymap. Add it or remove it from the script.")
            yield ("char", ch)


def mouse_burst(cap, rng, t, n):
    """Mouse movement: 8-byte reports (report id 1, buttons, 16-bit dx, 16-bit dy, wheel, pad)."""
    dx_total = rng.randint(-300, 300)
    dy_total = rng.randint(-200, 200)
    for i in range(n):
        dx = int(dx_total / n + rng.randint(-2, 2))
        dy = int(dy_total / n + rng.randint(-2, 2))
        data = struct.pack("<BBhhBB", 1, 0, dx, dy, 0, 0)
        cap.interrupt(MOUSE_DEV, data, t)
        t += rng.uniform(0.007, 0.009)
    return t


def mouse_click(cap, t):
    cap.interrupt(MOUSE_DEV, struct.pack("<BBhhBB", 1, 1, 0, 0, 0, 0), t)
    t += 0.09
    cap.interrupt(MOUSE_DEV, struct.pack("<BBhhBB", 1, 0, 0, 0, 0, 0), t)
    return t + 0.01


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--script", help="text file with what gets typed (default: built-in script)")
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--start", type=float, default=1799999340.0, help="capture start, Unix time")
    ap.add_argument("--out", default="build")
    ap.add_argument("--name", default="capture.pcap")
    ap.add_argument("--zip", default="plugged_in.zip")
    args = ap.parse_args()

    script = Path(args.script).read_text() if args.script else DEFAULT_SCRIPT
    rng = random.Random(args.seed)
    cap = Capture(args.start)
    t = args.start

    # some mouse activity before typing starts
    for _ in range(3):
        t = mouse_burst(cap, rng, t, rng.randint(15, 40))
        t += rng.uniform(0.4, 1.5)
    t = mouse_click(cap, t)
    t += rng.uniform(0.8, 1.6)

    typed = []
    shift_down = False
    for kind, val in tokenize(script):
        if kind == "special" and val == "GUI":
            if shift_down:
                cap.interrupt(KBD_DEV, kbd_report(0, 0), t); t += rng.uniform(0.03, 0.08); shift_down = False
            cap.interrupt(KBD_DEV, kbd_report(0x08, 0), t)
            t += rng.uniform(0.08, 0.15)
            cap.interrupt(KBD_DEV, kbd_report(0, 0), t)
            t += rng.uniform(0.6, 1.2)
            typed.append("[GUI]")
            continue
        if kind == "special":
            code, need_shift = SPECIAL[val], False
        else:
            code, need_shift = KEYMAP[val]
        if need_shift and not shift_down:
            cap.interrupt(KBD_DEV, kbd_report(0x02, 0), t)
            t += rng.uniform(0.04, 0.12)
            shift_down = True
        elif not need_shift and shift_down:
            cap.interrupt(KBD_DEV, kbd_report(0, 0), t)
            t += rng.uniform(0.03, 0.09)
            shift_down = False
        mod = 0x02 if shift_down else 0
        cap.interrupt(KBD_DEV, kbd_report(mod, code), t)
        t += rng.uniform(0.05, 0.13)
        cap.interrupt(KBD_DEV, kbd_report(mod, 0), t)
        t += rng.uniform(0.07, 0.28)
        if kind == "special" and val == "BACKSPACE":
            t += rng.uniform(0.15, 0.4)
        typed.append(val if kind == "char" else f"[{val}]")
        if kind == "special" and val == "ENTER":
            if shift_down:
                cap.interrupt(KBD_DEV, kbd_report(0, 0), t); t += 0.05; shift_down = False
            # pause, sometimes reach for the mouse
            t += rng.uniform(0.8, 2.5)
            if rng.random() < 0.7:
                t = mouse_burst(cap, rng, t, rng.randint(10, 35))
                if rng.random() < 0.5:
                    t = mouse_click(cap, t)
                t += rng.uniform(0.5, 1.2)
    if shift_down:
        cap.interrupt(KBD_DEV, kbd_report(0, 0), t)
        t += 0.05
    # trailing mouse activity
    t += rng.uniform(1, 2)
    t = mouse_burst(cap, rng, t, rng.randint(20, 40))
    t = mouse_click(cap, t)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    pcap = out / args.name
    cap.write(pcap)
    with zipfile.ZipFile(out / args.zip, "w", zipfile.ZIP_DEFLATED) as z:
        zi = zipfile.ZipInfo(f"plugged_in/{args.name}", date_time=(2027, 1, 16, 9, 0, 0))
        zi.compress_type = zipfile.ZIP_DEFLATED
        zi.external_attr = 0o100644 << 16
        z.writestr(zi, pcap.read_bytes())

    # expected result
    buf, lines = [], []
    for tok in typed:
        if tok == "[ENTER]":
            lines.append("".join(buf)); buf = []
        elif tok == "[BACKSPACE]":
            if buf:
                buf.pop()
        elif tok in ("[GUI]", "[TAB]"):
            continue
        else:
            buf.append(tok)
    if buf:
        lines.append("".join(buf))
    kbd = sum(1 for r in cap.records if r[3][11] == KBD_DEV and r[3][8] == ord("C"))
    mouse = sum(1 for r in cap.records if r[3][11] == MOUSE_DEV and r[3][8] == ord("C"))
    print(f"Packets: {len(cap.records)} (keyboard reports {kbd}, mouse reports {mouse})")
    print(f"Wrote {pcap} and {out / args.zip}")
    print("\nAnswer key (keep private). Text on screen after typing:")
    for l in lines:
        print("  " + l)


if __name__ == "__main__":
    main()
