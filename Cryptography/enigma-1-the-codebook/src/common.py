"""Helpers shared by every challenge's gen.py / solve.py."""
import re
from pathlib import Path

FLAG_RE = re.compile(r"^CF26\{([A-Z]+(?:_[A-Z]+)*)\}$")


def read_flag(src_dir):
    flag = (Path(src_dir) / "flag.txt").read_text().strip()
    m = FLAG_RE.match(flag)
    if not m:
        raise SystemExit(
            f"flag.txt must look like CF26{{WORD_WORD_WORD}} using only A-Z and _ "
            f"(Enigma has no digits or symbols). Got: {flag!r}")
    words = m.group(1).split("_")
    if any("X" in w for w in words):
        raise SystemExit("Flag words must not contain the letter X: "
                         "X is the space character inside Enigma messages.")
    return flag, words


def phrase_to_flag(enigma_words):
    return "CF26{" + "_".join(enigma_words) + "}"


def extract_flag(plaintext):
    """Every message ends '...SECRETXPHRASEXISX<words>XEND'."""
    m = re.search(r"SECRETXPHRASEXISX(.+)XEND$", plaintext)
    if not m:
        return None
    return phrase_to_flag(m.group(1).split("X"))
