#!/usr/bin/env python3
"""Draws screenshots/route_map.png for the write-up (it shows the answers).   Run:  python route_map.py"""
from pathlib import Path
from PIL import Image, ImageDraw
from gen import font

OUT = Path(__file__).resolve().parent.parent / "screenshots" / "route_map.png"
# line, colour, note, stops, {stop index: answer number}, dotted first part?
LEGS = [
    ("Bus T815", "#3d6fb5", "The wrong bus", ["Perpustakaan UM", "Eastin Hotel", "Phileo Damansara"], {2: "1"}, True),
    ("MRT Kajang Line", "#047940", "Towards Kajang. He fell asleep.", ["Phileo Damansara", "Pusat Bandar Damansara", "Semantan", "Muzium Negara", "Pasar Seni", "Merdeka"], {5: "2"}, False),
    ("LRT Ampang / Sri Petaling", "#c8641b", "Linkway from Merdeka, then one stop", ["Plaza Rakyat", "Masjid Jamek"], {}, False),
    ("LRT Kelana Jaya Line", "#d11242", "Towards Gombak, the wrong way", ["Masjid Jamek", "Dang Wangi", "Kampung Baru", "KLCC", "Ampang Park"], {}, False),
    ("MRT Putrajaya Line", "#9a7d00", "Walkway from the LRT, then two stops", ["Ampang Park", "Persiaran KLCC", "Conlay"], {2: "3"}, False),
]
W, ROW, X0, DX, TOP = 1500, 165, 560, 165, 150


def main():
    img = Image.new("RGB", (W, TOP + ROW * len(LEGS) - 20), "white")
    d = ImageDraw.Draw(img)
    d.text((50, 30), "Din's journey", font=font(40, True), fill="#1b2733")
    for r, (line, col, note, stops, answers, dotted) in enumerate(LEGS):
        y = TOP + r * ROW
        d.text((50, y - 32), line, font=font(29, True), fill=col)
        d.text((50, y + 6), note, font=font(23), fill="#5b6b7b")
        for i in range(len(stops) - 1):
            a, b = X0 + i * DX, X0 + (i + 1) * DX
            if dotted and i == 0:
                for x in range(a + 28, b - 14, 20):
                    d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=col)
            else:
                d.line((a, y, b, y), fill=col, width=11)
        for i, name in enumerate(stops):
            x = X0 + i * DX
            if i in answers:
                d.ellipse((x - 27, y - 27, x + 27, y + 27), fill=col)
                d.text((x, y), answers[i], font=font(30, True), fill="white", anchor="mm")
            else:
                d.ellipse((x - 14, y - 14, x + 14, y + 14), fill="white", outline=col, width=6)
            f = font(21, i in answers)
            rows = [""]
            for w in name.split():
                if rows[-1] and f.getlength(rows[-1] + " " + w) > DX - 14:
                    rows.append("")
                rows[-1] = (rows[-1] + " " + w).strip()
            for k, t in enumerate(rows):
                d.text((x, y + 48 + k * 26), t, font=f, fill="#1b2733", anchor="mm")
    OUT.parent.mkdir(exist_ok=True)
    img.save(OUT, optimize=True)
    print("wrote", OUT.name, img.size)


if __name__ == "__main__":
    main()
