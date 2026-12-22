"""Loading and searching the fictional content in data/."""
import json
import re
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

STOPWORDS = set("a about an and are for from i in is it my of on or that the their to was where with".split())


def load_json(name, replacements=None):
    text = (DATA_DIR / name).read_text(encoding="utf-8")
    for placeholder, value in (replacements or {}).items():
        text = text.replace(placeholder, value)
    return json.loads(text)


def _normalise(text):
    return " ".join(re.findall(r"[a-z0-9]+", text.lower().replace("'", "")))


def _terms(query):
    words = _normalise(query).split()
    useful = [word for word in words if word not in STOPWORDS] or words
    # A light plural rule, so that "clocks" also finds "clock".
    return [w[:-1] if len(w) > 3 and w.endswith("s") and not w.endswith("ss") else w for w in useful]


def search(query, items, text_of):
    """Return (results, exact).

    exact is True when every word matched. When nothing matches every word,
    the results that match the most words are returned instead, so a beginner's
    long query still gets somewhere.
    """
    terms = _terms(query)
    if not terms:
        return [], True
    scored = []
    for item in items:
        haystack = _normalise(text_of(item))
        scored.append((sum(term in haystack for term in terms), item))
    best = max((score for score, _ in scored), default=0)
    if best == 0:
        return [], True
    return [item for score, item in scored if score == best], best == len(terms)
