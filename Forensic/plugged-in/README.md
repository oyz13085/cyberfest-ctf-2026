# Plugged In (FOR-02) — Solution

**Category:** Forensics
**Difficulty:** Medium
**Author:** Ooi
**Flag:** `CF26{k3ystr0k3s_d0nt_l13}`

> Committee only. Do not share this file with participants.

## Challenge

> During setup, someone plugged a mystery USB device into the registration desk laptop. Our USB capture caught everything that happened next. What did they type?

**File given:** `plugged_in.zip` with `capture.pcap`, a Linux usbmon USB capture (618 packets).

## Hints (released at set times during the CTF)

1. Two USB devices are talking in this capture. Which one is the keyboard?
2. Every key press is just a number. Someone must have written down which number is which key... (search: USB HID usage table)
3. Did they make any typos? Keyboards have a key for fixing those.

## What was typed

```
[Windows key]notepad[ENTER]
flag for this challenge is[ENTER]
CF26{k3ystr0kes[BACKSPACE][BACKSPACE]3s_d0nt_l13}[ENTER]
```

On screen this becomes:

```
notepad
flag for this challenge is
CF26{k3ystr0k3s_d0nt_l13}
```

## Background: what a keyboard sends

A USB keyboard sends the computer an 8-byte report every time a key goes down or up:

```
02 00 06 00 00 00 00 00
│     │
│     └─ key code (0x06 = "c" in the HID usage table)
└─ modifier (0x02 = Left Shift, 0x20 = Right Shift, 0x08 = Windows key)
```

When the key is released, a report with key code `00` follows. Key codes come from the **USB HID usage table**: `0x04`–`0x1d` are a–z, `0x1e`–`0x27` are 1–0, `0x28` is Enter, `0x2a` is Backspace, `0x2c` is space, `0x2d` is `-`/`_`, `0x2f` is `[`/`{`, `0x30` is `]`/`}`.

## Solution

### Step 1: Open it and find the devices

In Wireshark, every packet is `URB_INTERRUPT in` on bus 1. Looking at the Source/Destination columns shows two devices: `1.3.1` and `1.4.1`.

- **Device 3** sends 8-byte reports that are mostly zeros, with one byte changing: `0000120000000000`, `0000000000000000`, ... That's a **keyboard**.
- **Device 4** sends bursts of reports every ~8 ms like `01000c000a000000`, with values that keep changing in the middle bytes. That's a **mouse** (movement in X and Y).

### Step 2: Extract the keyboard's data

Only take completed transfers (`C`, device to host) from device 3:

```
tshark -r capture.pcap -Y "usb.device_address == 3 && usb.urb_type == 'C' && usb.data_len == 8" -T fields -e usb.capdata > keys.txt
```

```
0800000000000000    ← Windows key
0000000000000000
0000110000000000    ← 0x11 = n
0000000000000000
0000120000000000    ← 0x12 = o
...
0200000000000000    ← Shift pressed
0200060000000000    ← Shift + 0x06 = C
0200090000000000    ← Shift + 0x09 = F
...
00002a0000000000    ← 0x2a = Backspace
```

In Wireshark's GUI, the same data shows as **Leftover Capture Data** (`usb.capdata`). Right-click it, **Apply as Column**, filter `usb.device_address == 3`, then **File → Export Packet Dissections → As CSV**.

### Step 3: Decode

A short Python script maps the codes, using Shift for uppercase and symbols, and handles Enter and Backspace:

```python
import sys
norm = {i + 0x04: c for i, c in enumerate("abcdefghijklmnopqrstuvwxyz")}
shft = {i + 0x04: c for i, c in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ")}
for i, (a, b) in enumerate(zip("1234567890", "!@#$%^&*()")):
    norm[0x1E + i], shft[0x1E + i] = a, b
for k, (a, b) in {0x2C: (" ", " "), 0x2D: ("-", "_"), 0x2F: ("[", "{"), 0x30: ("]", "}")}.items():
    norm[k], shft[k] = a, b

out = []
for line in open("keys.txt"):
    h = line.strip().replace(":", "")
    mod, key = int(h[0:2], 16), int(h[4:6], 16)
    if key == 0:
        continue                      # key released, or only a modifier
    if key == 0x28:
        out.append("\n")              # Enter
    elif key == 0x2A:
        if out: out.pop()             # Backspace removes the last character
    elif key in norm:
        out.append(shft[key] if mod & 0x22 else norm[key])
print("".join(out))
```

```
notepad
flag for this challenge is
CF26{k3ystr0k3s_d0nt_l13}
```

Online "USB keyboard pcap decoder" tools and well-known CTF scripts also work, as long as they handle Shift and Backspace.

## Common mistakes

- **Ignoring Backspace.** Decoding without it gives `CF26{k3ystr0kes3s_d0nt_l13}`. The player typed `k3ystr0kes`, deleted `es`, then typed `3s`.
- **Ignoring Shift.** Without the modifier byte, `CF26{` becomes `cf26[`, and `_` becomes `-`.
- **Decoding both devices.** The mouse's bytes turn into random letters and odd codes. Here they mostly fall between lines, so the flag still comes through, but filtering by device is the proper method.
- **Taking both `S` and `C` packets.** `S` (submit) packets from the host have no data. Only `C` (complete) packets carry key reports.
- **Older or newer Wireshark field names.** With HID descriptors present, newer Wireshark shows `usbhid.data` instead of `usb.capdata`. This capture has no descriptors, so `usb.capdata` works (tested with Wireshark/tshark 4.2).

## Shortcut checks (done 17 Dec 2026)

- [x] `strings -a capture.pcap` shows nothing readable (no flag, no "flag", no "CF26")
- [x] Decoding without Backspace gives a wrong flag
- [x] Decoding without Shift gives a wrong flag
- [x] Opens and dissects in tshark 4.2.2 (two devices, 142 keyboard and 167 mouse reports)
- [ ] Opened in the Wireshark GUI on Windows and Mac
- [ ] Playtested by someone other than the author

## Build notes

```
cd src && python3 make_plugged_in.py --seed 1
```

- Writes `build/capture.pcap` (link type 220, Linux usbmon) and `build/plugged_in.zip`, and prints the expected on-screen text.
- To change what's typed, put a script in a text file and pass `--script file.txt`. `[ENTER]`, `[BACKSPACE]`, `[TAB]` and `[GUI]` are special keys. The default script is the one above.
- Standard library only.

## Solver

`src/solve.py` solves it from the player files: `cd src && python3 solve.py ../dist/*.zip`
