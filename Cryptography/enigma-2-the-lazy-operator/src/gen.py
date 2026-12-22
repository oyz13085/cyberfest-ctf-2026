"""
Enigma II: The Lazy Operator (medium) -- generator.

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

ROTORS = ("I", "V", "III")
RING_NUMBERS = (14, 3, 22)
PLUGBOARD = "AR BY CF DJ EN GT HQ IL KS MW"
REFLECTOR = "B"
RINGS = "".join(chr(64 + n) for n in RING_NUMBERS)   # N C V

# The real Enigma keyboard is German QWERTZ, and its bottom row starts with P.
KEYBOARD_ROWS = ("QWERTZUIO", "ASDFGHJK", "PYXCVBNML")
CRIB = "CYBERFESTSTATUS"

# Operator 7 picks "three keys in a row" and slides one key right every cycle:
# day 1 row 1, day 2 row 2, day 3 row 3, day 4 row 1 moved right by one ...
START_COL = 3


def key_for_day(day):                      # day = 1, 2, 3 ...
    row = (day - 1) % 3
    col = START_COL + (day - 1) // 3
    return KEYBOARD_ROWS[row][col:col + 3]


TODAY = 7


def DATE(day):                             # day 1 is 22 December
    return 21 + day


MESSAGE_KEY = key_for_day(TODAY)           # -> ZUI

PAST_MESSAGES = {  # day: body after the crib (fictional, no X inside words)
    1: "XGENERATORXCHECKEDXALLXGOOD",
    2: "XNEWXBATTERIESXARRIVED",
    3: "XRADIOXROOMXCLEANED",
    4: "XVISITORSXFROMXMATHSXCLUB",
    5: "XPRINTERXOUTXOFXPAPER",
    6: "XCOFFEEXMACHINEXBROKEN",
}


def plaintext(words):
    return (CRIB + "XNIGHTXSHIFTXCOMPLETEXMUSEUMXDOORSXLOCKEDXALLXQUIET"
            "XTHEXSECRETXPHRASEXISX" + "X".join(words) + "XEND")


def all_keyboard_runs():
    return [r[i:i + 3] for r in KEYBOARD_ROWS for i in range(len(r) - 2)]


def main():
    flag, words = read_flag(HERE)
    pt = plaintext(words)
    assert MESSAGE_KEY in all_keyboard_runs()
    ct = Enigma(ROTORS, REFLECTOR, RINGS, MESSAGE_KEY, PLUGBOARD).encrypt(pt)

    # the crib must identify exactly one key among the 20 keyboard runs
    hits = [k for k in all_keyboard_runs()
            if Enigma(ROTORS, REFLECTOR, RINGS, k, PLUGBOARD).decrypt(ct).startswith(CRIB)]
    assert hits == [MESSAGE_KEY], hits

    DIST.mkdir(exist_ok=True)
    rings_txt = " ".join(f"{n:02d}" for n in RING_NUMBERS)
    (DIST / "codebook_page.txt").write_text(f"""\
+---------------------------------------------------------------------------+
|  CYBERFEST SIGNALS CLUB  -  ENIGMA I  -  KEY SHEET  -  DECEMBER           |
|  Reflector (Umkehrwalze): {REFLECTOR}                                               |
+------+-------------+--------------+-------------------------------+-------+
| Day  | Rotor order | Ring setting | Plugboard                     | Start |
|      | (L   M   R) | (L  M  R)    | Steckerverbindungen           |       |
+------+-------------+--------------+-------------------------------+-------+
|  {DATE(TODAY)}  | {ROTORS[0]:<4}{ROTORS[1]:<4}{ROTORS[2]:<3} | {rings_txt}     | {PLUGBOARD} |  ***  |
+------+-------------+--------------+-------------------------------+-------+
 *** NEW RULE FROM 22 DECEMBER: start positions are no longer printed here.
     The operator picks one at random for every message (the "message key").
 Ring settings are written as numbers: 01 = A, 02 = B ... 26 = Z
""")
    (DIST / "intercept.txt").write_text(f"""\
INTERCEPT LOG - CYBERFEST LISTENING POST
Received : {DATE(TODAY)} December, sender OPERATOR 7
Machine  : Enigma I
Message key: unknown

{groups_of_five(ct)}
""")
    log = "\n".join(
        f"   {DATE(d)} Dec   message key {key_for_day(d)}   sent: {CRIB}{body}..."
        for d, body in PAST_MESSAGES.items())
    (DIST / "operator_notebook.txt").write_text(f"""\
OPERATOR 7 - PRIVATE NOTEBOOK
---------------------------------------------------------------------------
New rule: pick a "random" message key every day. Who can remember random letters?
I made my own system. Nobody will ever notice.

Messages I sent this week:
{log}

I always start my reports the same way. It saves time.

The keyboard on this machine is odd, so I drew it:

    Q   W   E   R   T   Z   U   I   O
      A   S   D   F   G   H   J   K
    P   Y   X   C   V   B   N   M   L
""")

    print(f"[lazy-operator] generated, key = {MESSAGE_KEY}, flag = {flag}")


if __name__ == "__main__":
    main()
