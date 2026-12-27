"""Local GitHub-style interface. In external mode it only points at github.com."""
import markdown
from flask import Blueprint, abort, redirect, render_template, request
from markupsafe import Markup

from .content import search
from .repository import load_profiles, load_repositories


def render_markdown(text):
    # Safe because repository content comes from organizer-controlled files only.
    return Markup(markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"]))


def list_folder(repo, commit, folder):
    """Folders first, then files, each with the commit that last changed it."""
    prefix = f"{folder}/" if folder else ""
    folders, files = set(), set()
    for path in commit.files:
        if path.startswith(prefix):
            name, _, rest = path[len(prefix):].partition("/")
            (folders if rest else files).add(name)
    return [{"name": name, "path": prefix + name, "is_folder": is_folder,
             "commit": repo.last_change(commit, prefix + name)}
            for names, is_folder in ((folders, True), (files, False))
            for name in sorted(names, key=str.lower)]


def create_blueprint(settings):
    bp = Blueprint("github", __name__)

    if settings.github_mode == "external":
        # Never redirect to the target account: that would give the answer away.
        @bp.get("/")
        @bp.get("/<path:_ignored>")
        def home(_ignored=None):
            return redirect("https://github.com/")
        return bp

    profiles = {profile["username"]: profile for profile in load_profiles()}
    repos = load_repositories()

    def find_repo(owner, name):
        return next((r for r in repos if r.owner == owner.lower() and r.name == name.lower()), None) or abort(404)

    def find_commit(repo, ref):
        return repo.resolve(ref) or abort(404)

    @bp.get("/")
    def home():
        return render_template("github/home.html", repos=repos, profiles=profiles)

    @bp.get("/search")
    def search_page():
        query = request.args.get("q", "").strip()[:100]
        found_repos, exact = search(
            query, repos, lambda r: " ".join([r.owner, r.name, r.description, *r.topics]))
        found_users, users_exact = search(
            query, profiles.values(), lambda u: f"{u['username']} {u['name']} {u['bio']}")
        return render_template("github/search.html", query=query, repos=found_repos, exact=exact,
                               users=found_users, users_exact=users_exact, profiles=profiles)

    @bp.get("/<owner>")
    def profile(owner):
        user = profiles.get(owner.lower()) or abort(404)
        return render_template("github/profile.html", user=user,
                               repos=[r for r in repos if r.owner == user["username"]])

    @bp.get("/<owner>/<name>")
    def repo(owner, name):
        return tree(owner, name, "main", "")

    @bp.get("/<owner>/<name>/tree/<ref>/")
    @bp.get("/<owner>/<name>/tree/<ref>/<path:path>")
    def tree(owner, name, ref, path=""):
        found = find_repo(owner, name)
        commit = find_commit(found, ref)
        path = path.strip("/")
        entries = list_folder(found, commit, path) or abort(404)
        readme = commit.files.get(f"{path}/README.md" if path else "README.md")
        return render_template("github/tree.html", repo=found, commit=commit, ref=ref, path=path,
                               entries=entries, readme=readme and render_markdown(readme))

    @bp.get("/<owner>/<name>/blob/<ref>/<path:path>")
    def blob(owner, name, ref, path):
        found = find_repo(owner, name)
        commit = find_commit(found, ref)
        text = commit.files.get(path)
        if text is None:
            abort(404)
        rendered = render_markdown(text) if path.endswith(".md") else None
        return render_template("github/blob.html", repo=found, commit=commit, ref=ref, path=path,
                               lines=text.splitlines(), rendered=rendered,
                               last=found.last_change(commit, path))

    @bp.get("/<owner>/<name>/commits")
    @bp.get("/<owner>/<name>/commits/<path:path>")
    def commits(owner, name, path=None):
        found = find_repo(owner, name)
        history = found.history(path) or abort(404)
        return render_template("github/commits.html", repo=found, commits=history, path=path)

    @bp.get("/<owner>/<name>/commit/<ref>")
    def commit(owner, name, ref):
        found = find_repo(owner, name)
        return render_template("github/commit.html", repo=found, commit=find_commit(found, ref))

    return bp
