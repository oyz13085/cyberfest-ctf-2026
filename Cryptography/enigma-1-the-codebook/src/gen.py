"""
Enigma I: The Codebook (easy) -- generator.

Edit flag.txt, then run:  python gen.py
Rewrites the .txt files in ../dist. If the flag changes, also update
../challenge.yml, ../README.md and the screenshots by hand.
"""
from pathlib import Path

from common import read_flag
from enigma import Enigma, groups_of_five

HERE = Path(__file__).resolve().parent
CHALL = HERE.parent
DIST = CHALL / "dist"

# ---- today's settings, exactly as printed on the codebook page ----
ROTORS = ("II", "IV", "I")
RING_NUMBERS = (5, 12, 20)          # Enigma I rings were printed as 01-26
PLUGBOARD = "AQ BJ CW DM EZ FO GU HK IP LS"
START = "MUS"
REFLECTOR = "B"

RINGS = "".join(chr(64 + n) for n in RING_NUMBERS)   # 05 12 20 -> E L T


def plaintext(words):
    return ("CYBERFESTXARCHIVEXTOXALLXNEWXMEMBERSXWELCOMEXTOXTHEXCIPHERXROOM"
            "XYOUXHAVEXSETXTHEXMACHINEXCORRECTLYXTHEXSECRETXPHRASEXISX"
            + "X".join(words) + "XEND")


def main():
    flag, words = read_flag(HERE)
    pt = plaintext(words)
    ct = Enigma(ROTORS, REFLECTOR, RINGS, START, PLUGBOARD).encrypt(pt)
    assert Enigma(ROTORS, REFLECTOR, RINGS, START, PLUGBOARD).decrypt(ct) == pt

    DIST.mkdir(exist_ok=True)
    rings_txt = " ".join(f"{n:02d}" for n in RING_NUMBERS)
    (DIST / "codebook_page.txt").write_text(f"""\
+------------------------------------------------------------------------------+
|  CYBERFEST SIGNALS CLUB  -  ENIGMA I  -  KEY SHEET  -  DECEMBER              |
|  GEHEIM! (SECRET)  Destroy this page at the end of the day.                  |
+------------------------------------------------------------------------------+
|  Reflector (Umkehrwalze): {REFLECTOR}                                                  |
+------+-------------+--------------+-------------------------------+----------+
| Day  | Rotor order | Ring setting | Plugboard                     | Start    |
|      | Walzenlage  | Ringstellung | Steckerverbindungen           | Grund-   |
|      | (L   M   R) | (L  M  R)    |                               | stellung |
+------+-------------+--------------+-------------------------------+----------+
|  19  | V   III II  | 18 02 09     | BT CK DQ EV FW GN HY IR JM LP | QWA      |
|  20  | IV  I   III | 11 25 06     | AZ BW CL DH EI FS GR JK MO QU | TOP      |
|  21  | {ROTORS[0]:<4}{ROTORS[1]:<4}{ROTORS[2]:<3} | {rings_txt}     | {PLUGBOARD} | {START}      |
+------+-------------+--------------+-------------------------------+----------+
   Ring settings are written as numbers: 01 = A, 02 = B ... 26 = Z
""")
    (DIST / "intercept.txt").write_text(f"""\
INTERCEPT LOG - CYBERFEST LISTENING POST
Date received : 21 December
Machine       : Enigma I
Message (sent in groups of five letters, as operators always did):

{groups_of_five(ct)}
""")

    print(f"[codebook] generated, flag = {flag}")


if __name__ == "__main__":
    main()
