"""A tiny read-only model of a Git repository, built from folders in data/github.

Each folder under commits/ holds only the files that commit added or changed.
tools/export_github_repo.py replays the same folders into a real Git repository,
so the local and external versions always have identical content.
"""
import difflib
import hashlib
import json
from dataclasses import dataclass, field

from .content import DATA_DIR

GITHUB_DIR = DATA_DIR / "github"


@dataclass
class Commit:
    sha: str
    message: str
    body: str
    date: str
    changed: dict  # path -> new text (None when the file was deleted)
    files: dict    # path -> text, the full tree after this commit
    before: dict   # the full tree before this commit

    @property
    def short(self):
        return self.sha[:7]

    def diffs(self):
        """Yield (path, lines) where each line is (kind, text)."""
        for path in sorted(self.changed):
            old = (self.before.get(path) or "").splitlines()
            new = (self.changed[path] or "").splitlines()
            lines = []
            for line in list(difflib.unified_diff(old, new, lineterm=""))[2:]:
                kind = {"+": "added", "-": "removed", "@": "hunk"}.get(line[:1], "same")
                lines.append((kind, line))
            yield path, lines


@dataclass
class Repository:
    owner: str
    name: str
    description: str
    topics: list
    stars: int
    commits: list = field(default_factory=list)  # oldest first

    @property
    def head(self):
        return self.commits[-1]

    def resolve(self, ref):
        if ref == "main":
            return self.head
        if len(ref) < 7:
            return None
        return next((c for c in self.commits if c.sha.startswith(ref)), None)

    def history(self, path=None):
        """Commits, newest first, optionally only those touching a path."""
        return [c for c in reversed(self.commits) if path is None or path in c.changed]

    def last_change(self, commit, path):
        """The most recent commit, up to the given one, that touched a file or folder."""
        upto = self.commits[: self.commits.index(commit) + 1]
        return next(c for c in reversed(upto)
                    if any(p == path or p.startswith(path + "/") for p in c.changed))


def _read_repository(folder):
    meta = json.loads((folder / "repo.json").read_text(encoding="utf-8"))
    repo = Repository(meta["owner"], meta["name"], meta["description"], meta["topics"], meta["stars"])
    tree, parent = {}, ""
    for entry in meta["commits"]:
        root = folder / "commits" / entry["dir"]
        changed = {p.relative_to(root).as_posix(): p.read_text(encoding="utf-8")
                   for p in sorted(root.rglob("*")) if p.is_file()}
        changed.update({path: None for path in entry.get("deleted", [])})
        before = dict(tree)
        for path, text in changed.items():
            if text is None:
                tree.pop(path, None)
            else:
                tree[path] = text
        body = entry.get("body", "")
        fingerprint = json.dumps([parent, repo.owner, repo.name, entry["message"], body, entry["date"], changed])
        sha = hashlib.sha1(fingerprint.encode()).hexdigest()
        repo.commits.append(Commit(sha, entry["message"], body, entry["date"], changed, dict(tree), before))
        parent = sha
    return repo


def load_profiles():
    return json.loads((GITHUB_DIR / "profiles.json").read_text(encoding="utf-8"))


def load_repositories():
    repos = [_read_repository(path.parent) for path in sorted((GITHUB_DIR / "repos").glob("*/repo.json"))]
    return sorted(repos, key=lambda repo: repo.head.date, reverse=True)
