"""
Enigma I (3-rotor Wehrmacht/Luftwaffe machine) simulator.

Same behaviour as CyberChef's "Enigma" operation, so anything made here can
be checked there. Only letters A-Z are encrypted; everything else is dropped.

    from enigma import Enigma
    m = Enigma(rotors=("II", "IV", "I"), rings="ELT", positions="ABC",
               plugboard="AV BS CG")
    print(m.encrypt("HELLO"))
"""

A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

# wiring, turnover letter (the rotor steps its neighbour when it moves off it)
ROTORS = {
    "I":   ("EKMFLGDQVZNTOWYHXUSPAIBRCJ", "Q"),
    "II":  ("AJDKSIRUXBLHWTMCQGZNPYFVOE", "E"),
    "III": ("BDFHJLCPRTXVZNYEIWGAKMUSQO", "V"),
    "IV":  ("ESOVPZJAYQUIRHXLNFTGKDCMWB", "J"),
    "V":   ("VZBRGITYUPSDNHLXAWMJQOFECK", "Z"),
}
REFLECTORS = {
    "B": "YRUHQSLDPXNGOKMIEBFZCWVJAT",
    "C": "FVPJIAOYEDRZXWGCTKUQSBNMHL",
}


def letters_only(text):
    return "".join(c for c in text.upper() if c in A)


def groups_of_five(text):
    return " ".join(text[i:i + 5] for i in range(0, len(text), 5))


def parse_plugboard(spec):
    """'AB CD' -> list where plug[i] is the letter i is swapped with."""
    plug = list(range(26))
    seen = set()
    for pair in spec.split():
        if len(pair) != 2 or pair[0] == pair[1]:
            raise ValueError(f"bad plug pair {pair!r}")
        a, b = A.index(pair[0]), A.index(pair[1])
        if a in seen or b in seen:
            raise ValueError(f"letter used twice in plugboard: {pair}")
        seen |= {a, b}
        plug[a], plug[b] = b, a
    return plug


class Enigma:
    def __init__(self, rotors=("I", "II", "III"), reflector="B",
                 rings="AAA", positions="AAA", plugboard=""):
        self.names = tuple(rotors)                       # left, middle, right
        self.fwd = [[A.index(c) for c in ROTORS[n][0]] for n in rotors]
        self.bwd = []
        for f in self.fwd:
            inv = [0] * 26
            for i, o in enumerate(f):
                inv[o] = i
            self.bwd.append(inv)
        self.notch = [A.index(ROTORS[n][1]) for n in rotors]
        self.rings = [A.index(c) for c in rings]
        self.pos = [A.index(c) for c in positions]
        self.refl = [A.index(c) for c in REFLECTORS[reflector]]
        self.plug = parse_plugboard(plugboard)

    def step(self):
        p, n = self.pos, self.notch
        if p[1] == n[1]:            # double step: middle at its notch moves
            p[0] = (p[0] + 1) % 26  # itself and the left rotor
            p[1] = (p[1] + 1) % 26
        elif p[2] == n[2]:
            p[1] = (p[1] + 1) % 26
        p[2] = (p[2] + 1) % 26

    def scramble(self, c):
        """Rotors + reflector at the current position (no plugboard, no step)."""
        for i in (2, 1, 0):
            sh = self.pos[i] - self.rings[i]
            c = (self.fwd[i][(c + sh) % 26] - sh) % 26
        c = self.refl[c]
        for i in (0, 1, 2):
            sh = self.pos[i] - self.rings[i]
            c = (self.bwd[i][(c + sh) % 26] - sh) % 26
        return c

    def scrambler(self):
        """The whole 26-letter permutation at the current position."""
        return [self.scramble(c) for c in range(26)]

    def press(self, c):
        self.step()
        return self.plug[self.scramble(self.plug[c])]

    def encrypt(self, text):
        return "".join(A[self.press(A.index(c))] for c in letters_only(text))

    decrypt = encrypt  # Enigma is its own inverse

    def positions(self):
        return "".join(A[p] for p in self.pos)
