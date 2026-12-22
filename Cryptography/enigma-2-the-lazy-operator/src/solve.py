"""Solver for Enigma II: The Lazy Operator. Uses only what the player is given."""
from itertools import product
from pathlib import Path

from common import extract_flag
from enigma import A, Enigma, letters_only

DIST = Path(__file__).resolve().parent.parent / "dist"

# from codebook_page.txt
ROTORS = ("I", "V", "III")
RINGS = "NCV"                       # 14 03 22
PLUGBOARD = "AR BY CF DJ EN GT HQ IL KS MW"
CRIB = "CYBERFESTSTATUS"            # every message in the notebook starts with it

ct = letters_only((DIST / "intercept.txt").read_text().split("Message key: unknown")[1])


def try_key(key):
    pt = Enigma(ROTORS, "B", RINGS, key, PLUGBOARD).decrypt(ct)
    return pt if pt.startswith(CRIB) else None


# Path 1: the operator's habit. Keys are three keys in a row on the QWERTZ keyboard.
rows = ("QWERTZUIO", "ASDFGHJK", "PYXCVBNML")
runs = [r[i:i + 3] for r in rows for i in range(len(r) - 2)]
found = [(k, pt) for k in runs if (pt := try_key(k))]
print(f"keyboard-run candidates tried: {len(runs)}, hits: {[k for k, _ in found]}")

# Path 2: brute force all 17,576 start positions with the crib
if not found:
    found = [(k, pt) for k in ("".join(p) for p in product(A, repeat=3))
             if (pt := try_key(k))]
    print(f"brute force hits: {[k for k, _ in found]}")

key, pt = found[0]
print(pt)
print(extract_flag(pt))
