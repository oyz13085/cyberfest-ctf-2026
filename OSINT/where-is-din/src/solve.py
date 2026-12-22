#!/usr/bin/env python3
"""Solver for Where Is Din?   Run:  python solve.py
The clues are typed in from dist/last_messages.png. network.json holds the official stop lists.
Every step tries ALL possibilities and stops if more than one fits, so it also proves there is one answer."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
net = json.loads((HERE / "network.json").read_text(encoding="utf-8"))
RAIL, BUS = net["rail"], net["bus"]
# Stations with different names that are joined by a walkway
LINKED = [("MERDEKA", "PLAZA RAKYAT")]


def one(options, what):
    options = sorted(set(options))
    assert len(options) == 1, f"{what}: expected one answer, got {options}"
    print(f"{what}: {options[0]}")
    return options[0]


def ride(line, start, towards, stops):
    s = RAIL[line]
    step = 1 if s.index(towards) > s.index(start) else -1
    return s[s.index(start) + step * stops]


# 1. A bus from the UM library that passes Eastin Hotel and then reaches an MRT station
route = one((r for r, s in BUS.items() if "PERPUSTAKAAN UM" in " ".join(s) and "EASTIN HOTEL" in s), "Bus")
stop = BUS[route][BUS[route].index("EASTIN HOTEL") + 1]
first = one((n for s in RAIL.values() for n in s if f"MRT {n} " in stop + " "), "Dropped at")

# 2. Towards Kajang, plan to change at the art market station (Pasar Seni), one stop too late
line = one((l for l, s in RAIL.items() if first in s and "KAJANG" in s), "Line")
assert "PASAR SENI" in RAIL["LRT Kelana Jaya Line"] and "UNIVERSITI" in RAIL["LRT Kelana Jaya Line"]
assert RAIL[line].index(first) < RAIL[line].index("PASAR SENI") < RAIL[line].index("KAJANG")
second = one([ride(line, "PASAR SENI", "KAJANG", 1)], "Woke up at")

# 3. Linkway to the LRT next door, then one stop to a station on the line that serves Universiti
door = one([b if a == second else a for a, b in LINKED if second in (a, b)], "LRT next door")
home = one((l for l, s in RAIL.items() if "UNIVERSITI" in s), "Line home")
near = {n for l, s in RAIL.items() if l.startswith("LRT") and door in s
        for i in (s.index(door) - 1, s.index(door) + 1) if 0 <= i < len(s) for n in [s[i]]}
change = one((n for n in near if n in RAIL[home]), "Changed at")

# 4. Wrong way: Twin Towers (KLCC), then off at the next station
wrong_end = one((e for e in (RAIL[home][0], RAIL[home][-1])
                 if (RAIL[home].index("KLCC") > RAIL[home].index(change)) == (RAIL[home].index(e) > RAIL[home].index(change))),
                "Going towards")
off = one([ride(home, "KLCC", wrong_end, 1)], "Got off at")

# 5. MRT towards Putrajaya, two stops
last_line = one((l for l, s in RAIL.items() if l.startswith("MRT") and off in s and "PUTRAJAYA SENTRAL" in s), "Line")
third = one([ride(last_line, off, "PUTRAJAYA SENTRAL", 2)], "Phone died at")

flag = "CF26{" + "_".join(n.lower().replace(" ", "_") for n in (first, second, third)) + "}"
print(flag)
assert flag == (HERE / "flag.txt").read_text().strip(), "does not match flag.txt"
print("PASS")
