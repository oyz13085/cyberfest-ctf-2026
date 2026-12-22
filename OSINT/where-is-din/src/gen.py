#!/usr/bin/env python3
"""Draws dist/last_messages.png from chat.json.   Needs Pillow:  pip install pillow
Edit chat.json, then run:  python gen.py"""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "dist" / "last_messages.png"
W, PAD, BUBBLE = 1080, 36, 800


def font(size, bold=False):
    names = ["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"] if bold else \
            ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"]
    for n in names:
        try:
            return ImageFont.truetype(n, size)
        except OSError:
            pass
    raise SystemExit("No usable font found: add a .ttf name to font()")


TEXT, SMALL, NAME = font(38), font(27), font(44, True)


def wrap(text, width):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if TEXT.getlength(trial) > width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur]


def main():
    chat = json.loads((HERE / "chat.json").read_text(encoding="utf-8"))
    rows, y = [], 190
    for i, (who, time, text) in enumerate(chat["messages"]):
        lines = wrap(text, BUBBLE - 56)
        w = max([TEXT.getlength(l) for l in lines] + [SMALL.getlength(time)]) + 56
        h = len(lines) * 50 + 74
        if i and chat["messages"][i - 1][0] != who:
            y += 14
        rows.append((who, time, lines, y, int(w), h))
        y += h + 14
    img = Image.new("RGB", (W, y + 30), "#eef0f3")
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, W, 150), fill="#243b53")
    d.ellipse((36, 30, 126, 120), fill="#f0b429")
    d.text((81, 75), chat["contact"][0], font=NAME, fill="#243b53", anchor="mm")
    d.text((154, 28), chat["contact"], font=NAME, fill="white")
    d.text((154, 88), chat["status"], font=SMALL, fill="#c9d5e1")
    for who, time, lines, top, w, h in rows:
        x = W - PAD - w if who == "me" else PAD
        d.rounded_rectangle((x, top, x + w, top + h), 26, fill="#cfe3f7" if who == "me" else "white")
        for n, line in enumerate(lines):
            d.text((x + 28, top + 14 + n * 50), line, font=TEXT, fill="#1b2733")
        d.text((x + w - 28, top + h - 14), time, font=SMALL, fill="#5b6b7b", anchor="rs")
    OUT.parent.mkdir(exist_ok=True)
    img.save(OUT, optimize=True)
    print("wrote", OUT.name, img.size)


if __name__ == "__main__":
    main()
