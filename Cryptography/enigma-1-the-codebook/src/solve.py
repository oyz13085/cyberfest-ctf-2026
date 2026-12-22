"""Solver for Enigma I: The Codebook. Uses only what the player is given."""
from pathlib import Path

from common import extract_flag
from enigma import Enigma, letters_only

DIST = Path(__file__).resolve().parent.parent / "dist"

# row 21 of codebook_page.txt
ROTORS = ("II", "IV", "I")
RINGS = "ELT"                      # 05 12 20
PLUGBOARD = "AQ BJ CW DM EZ FO GU HK IP LS"
START = "MUS"

ct_text = (DIST / "intercept.txt").read_text().split("five letters, as operators always did):")[1]
pt = Enigma(ROTORS, "B", RINGS, START, PLUGBOARD).decrypt(letters_only(ct_text))
print(pt)
print(extract_flag(pt))
