"""
Solver for Enigma III: Weather Report. Uses only what the player is given:
  - rotor order IV II V, rings 01 01 01 (torn codebook page)
  - the format of an old weather report (crib)
  - callsigns are 3-6 letters, so the crib starts at letter 4..7

Steps, same as Bletchley Park:
  1. place the crib using "Enigma never encrypts a letter to itself"
  2. run a Bombe (Turing's logic plus Welchman's diagonal board) over all 17,576
     start positions to find the rotor positions and most of the plugboard
  3. finish the plugboard by making the text readable
"""
from pathlib import Path

from common import extract_flag
from enigma import A, Enigma, letters_only

ROTORS = ("IV", "II", "V")
RINGS = "AAA"
FORMAT = "WEATHERREPORTXCYBERFESTXCAMPUS"   # from the old report
DRAG_CRIB = "WEATHERREPORT"
BOMBE_CRIB = "WEATHERREPORTXCYBER"           # short enough to avoid a middle-rotor step
OFFSETS = range(4, 8)                        # callsign (3-6 letters) + X

WORDS = set("""
A ABOUT AFTER ALL ALSO AND ANY ARE AT BE BEAT BUT BY CAMPUS CLEAR CLOUDY COLD CYBERFEST
DAY DRY EAST END FOG FOR FROM GOOD HAS HAVE HEAVY HIGH HOT IN IS IT LATE LATER LIGHT LOW
MACHINE MESSAGE MORNING NIGHT NO NONE NORTH NOT NOW OF ON OR OUT PHRASE RAIN REPORT
SECRET SKY SNOW SOUTH STORM STRONG SUN SUNNY THE THIS TO TODAY TOMORROW WARM WE WEATHER
WEST WIND WITH
""".split())


def crib_positions(ct, crib, offsets):
    """Offsets where no crib letter sits on top of the same ciphertext letter."""
    return [o for o in offsets
            if all(ct[o + i] != c for i, c in enumerate(crib))]


def menu_loops(ct, crib, off):
    """Loops in the Bombe menu = edges - letters + connected groups."""
    parent = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            x = parent[x]
        return x
    for i, p in enumerate(crib):
        parent[find(p)] = find(ct[off + i])
    letters = set(crib) | set(ct[off:off + len(crib)])
    groups = len({find(x) for x in letters})
    return len(crib) - len(letters) + groups


def _tables():
    m = Enigma(ROTORS, "B", RINGS, "AAA")
    # forward / backward through one rotor at offset s (ring A)
    F = [[[(m.fwd[i][(c + s) % 26] - s) % 26 for c in range(26)] for s in range(26)]
         for i in range(3)]
    B = [[[(m.bwd[i][(c + s) % 26] - s) % 26 for c in range(26)] for s in range(26)]
         for i in range(3)]
    # middle -> left -> reflector -> left -> middle, for every (left, middle) pair
    inner = {}
    for sl in range(26):
        for sm in range(26):
            inner[sl, sm] = [B[1][sm][B[0][sl][m.refl[F[0][sl][F[1][sm][c]]]]]
                             for c in range(26)]
    return m, F, B, inner


def bombe(ct, crib, off):
    """Return [(start positions, partial stecker list)] for every surviving setting."""
    m, F, B, inner = _tables()
    adj = [[] for _ in range(26)]
    for i, p in enumerate(crib):
        a, b = A.index(p), A.index(ct[off + i])
        adj[a].append((b, i))
        adj[b].append((a, i))
    test = max(range(26), key=lambda x: len(adj[x]))

    stops = []
    for start in range(26 ** 3):
        pos = [start // 676, (start // 26) % 26, start % 26]
        m.pos = pos[:]
        for _ in range(off):
            m.step()
        E = []
        for _ in crib:
            m.step()
            sl, sm, sr = m.pos
            inn = inner[sl, sm]
            Fr, Br = F[2][sr], B[2][sr]
            E.append([Br[inn[Fr[c]]] for c in range(26)])

        for h in range(26):
            val = [-1] * 26
            stack = []
            ok = True

            def assign(u, a):
                if val[u] == -1:
                    val[u] = a
                    stack.append(u)
                    return True
                return val[u] == a
            if not (assign(test, h) and assign(h, test)):
                continue
            while stack and ok:
                u = stack.pop()
                a = val[u]
                for v, k in adj[u]:
                    w = E[k][a]
                    if not (assign(v, w) and assign(w, v)):
                        ok = False
                        break
            if ok:
                stops.append(("".join(A[p] for p in pos), val))
    return stops


def score(pt):
    return sum(len(w) ** 2 for w in pt.split("X") if w in WORDS)


def finish_plugboard(ct, positions, val):
    """Known pairs from the Bombe, then greedily add pairs that make more words."""
    pairs = {frozenset((A[u], A[v])) for u, v in enumerate(val) if v not in (-1, u)}
    free = [A[u] for u in range(26) if val[u] == -1]

    def decrypt(ps):
        return Enigma(ROTORS, "B", RINGS, positions,
                      " ".join("".join(sorted(p)) for p in ps)).decrypt(ct)
    best = decrypt(pairs)
    improved = True
    while improved:
        improved = False
        for i, a in enumerate(free):
            for b in free[i + 1:]:
                trial = pairs | {frozenset((a, b))}
                pt = decrypt(trial)
                if score(pt) > score(best):
                    best, pairs, improved = pt, trial, True
                    free = [c for c in free if c not in (a, b)]
                    break
            if improved:
                break
    return " ".join(sorted("".join(sorted(p)) for p in pairs)), best


def solve(ct, verbose=False):
    offs = crib_positions(ct, DRAG_CRIB, OFFSETS)
    if verbose:
        print(f"crib '{DRAG_CRIB}' can only sit at offset(s): {offs}")
    results = []
    for off in offs:
        stops = bombe(ct, BOMBE_CRIB, off)
        if verbose:
            print(f"offset {off}: menu has {menu_loops(ct, BOMBE_CRIB, off)} loops, "
                  f"bombe stops: {len(stops)}")
        for positions, val in stops:
            plugs, pt = finish_plugboard(ct, positions, val)
            if verbose:
                print(f"  stop {positions}  plugboard {plugs}\n  {pt}")
            results.append((off, positions, plugs, pt))
    return max(results, key=lambda r: score(r[3])) if results else None


if __name__ == "__main__":
    dist = Path(__file__).resolve().parent.parent / "dist"
    ct = letters_only((dist / "intercept.txt").read_text().split("Message key: unknown")[1])
    off, positions, plugs, pt = solve(ct, verbose=True)
    print(f"\nbest: offset {off}, start {positions}, plugboard {plugs}")
    print(pt)
    print(extract_flag(pt))
