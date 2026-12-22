"""
Enigma III: Weather Report (hard) -- generator.

Edit flag.txt, then run:  python gen.py      (takes a minute or two)
It searches for a start position + plugboard where the challenge is fair:
  * the crib fits at exactly one offset (no-self-encryption rule)
  * the middle rotor does not step inside the crib (CyberChef's Bombe needs this)
  * the Bombe menu has enough loops, and our Bombe solver recovers the flag
Then rewrites the evidence files in ../dist. bombe_guide.txt and bombe_practice.png use
their own practice message and never change. If the flag changes, also update
../challenge.yml, ../README.md and the screenshots by hand.
"""
import random
from pathlib import Path

import solve
from common import extract_flag, read_flag
from enigma import A, Enigma, groups_of_five

HERE = Path(__file__).resolve().parent
CHALL = HERE.parent
DIST = CHALL / "dist"

ROTORS, RINGS = solve.ROTORS, solve.RINGS
CALLSIGN = "HERON"                    # today's sender, never shown to players
OLD_REPORT = ("FALCONXWEATHERREPORTXCYBERFESTXCAMPUSXSKYXCLEARXWINDXLIGHTXFROMXNORTH"
              "XRAINXNONEXEND")
N_PLUGS = 6
SEED = 2026


def plaintext(words):
    return (CALLSIGN + "X" + solve.FORMAT + "XSKYXCLOUDYXWINDXSTRONGXFROMXWEST"
            "XRAINXLATERXTHEXSECRETXPHRASEXISX" + "X".join(words) + "XEND")


def middle_rotor_safe(positions, presses):
    """True if the middle rotor never moves during the first `presses` key presses."""
    m = Enigma(ROTORS, "B", RINGS, positions)
    start = m.pos[:2]
    for _ in range(presses):
        m.step()
    return m.pos[:2] == start


def main():
    flag, words = read_flag(HERE)
    pt = plaintext(words)
    off = len(CALLSIGN) + 1
    assert off in solve.OFFSETS
    presses = off + len(solve.BOMBE_CRIB)
    rng = random.Random(SEED)
    letters = [c for c in A if c != "X"]          # keep X (the space) unplugged

    # sanity check: the solver's fast scrambler tables match the real machine
    m, F, B, inner = solve._tables()
    t = Enigma(ROTORS, "B", RINGS, "QDH")
    assert t.scrambler() == [B[2][7][inner[16, 3][F[2][7][c]]] for c in range(26)]

    # right-rotor positions that don't reach the turnover during the crib
    safe_right = [r for r in A if middle_rotor_safe("AA" + r, presses)]
    for attempt in range(1, 20000):
        positions = rng.choice(A) + rng.choice(A) + rng.choice(safe_right)
        if not middle_rotor_safe(positions, presses):
            continue
        sample = rng.sample(letters, 2 * N_PLUGS)
        plugs = " ".join(sample[i] + sample[i + 1] for i in range(0, 2 * N_PLUGS, 2))
        ct = Enigma(ROTORS, "B", RINGS, positions, plugs).encrypt(pt)
        if solve.crib_positions(ct, solve.DRAG_CRIB, solve.OFFSETS) != [off]:
            continue
        if solve.menu_loops(ct, solve.BOMBE_CRIB, off) < 3:
            continue
        print(f"attempt {attempt}: start {positions}, plugs {plugs} -> running bombe...")
        res = solve.solve(ct)
        if res and res[3] == pt and len(solve.bombe(ct, solve.BOMBE_CRIB, off)) <= 3:
            break
        print("  not solvable cleanly, trying another key")
    else:
        raise SystemExit("no fair key found, change SEED")

    loops = solve.menu_loops(ct, solve.BOMBE_CRIB, off)
    stops = solve.bombe(ct, solve.BOMBE_CRIB, off)
    bombe_val = next(v for p, v in stops if p == positions)
    found = sorted({"".join(sorted(A[u] + A[v])) for u, v in enumerate(bombe_val)
                    if v not in (-1, u)})
    missing = sorted(set(plugs.split()) - {p for p in found} -
                     {p[::-1] for p in found})

    DIST.mkdir(exist_ok=True)
    (DIST / "intercept.txt").write_text(f"""\
INTERCEPT LOG - CYBERFEST LISTENING POST
Received : 30 December, 06:00, sender unknown
Machine  : Enigma I
Message key: unknown

{groups_of_five(ct)}
""")
    (DIST / "torn_codebook_page.txt").write_text(f"""\
+------------------------------------------------------------------+
|  CYBERFEST SIGNALS CLUB  -  ENIGMA I  -  KEY SHEET  -  DECEMBER  |
|  Reflector (Umkehrwalze): B                                      |
|  Ring settings: 01 = A, 02 = B ... 26 = Z                        |
+------+-------------+--------------+----------------------------
| Day  | Rotor order | Ring setting | Plugboard (Stecker
|      | (L   M   R) | (L  M  R)    |
+------+-------------+--------------+------\\
|  30  | {ROTORS[0]:<4}{ROTORS[1]:<4}{ROTORS[2]:<3} | 01 01 01     |  ##### \\      (the rest of
+------+-------------+--------------+---\\    \\      the page is torn off)
                                         \\____\\
""")
    (DIST / "old_weather_report.txt").write_text(f"""\
LISTENING POST FILE: WEATHER REPORT OF 23 DECEMBER, 06:00
Decoded in full (we had the whole codebook page that day)
---------------------------------------------------------
{OLD_REPORT}

Our notes:
 - Every station sends a weather report at 06:00, in exactly this format:
   <CALLSIGN> X WEATHERREPORT X CYBERFEST X CAMPUS X <the weather> ...
 - Station callsigns are 3 to 6 letters long.
 - Strange but true: in every message we have ever decoded, no letter was ever
   encrypted as itself. An A never becomes an A, a B never becomes a B.
""")

    print(f"[weather-report] generated, start {positions}, plugs {plugs}, flag = {flag}")
    print(f"  bombe stops: {len(stops)}, loops: {loops}, missing pairs after bombe: {missing}")
    assert extract_flag(pt) == flag


if __name__ == "__main__":
    main()
