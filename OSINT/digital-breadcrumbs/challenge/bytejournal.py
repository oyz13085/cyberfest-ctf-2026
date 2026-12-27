"""ByteJournal: the fictional blog platform, and the only place the flag is served."""
import hmac

from flask import Blueprint, abort, render_template, request

from .content import load_json, search

FORUM_USERNAME = "archived_signal"


def _same_name(given, expected):
    given = given.strip().lstrip("@").lower()[:100]
    return hmac.compare_digest(given.encode(), expected.lower().encode())


def create_blueprint(settings):
    bp = Blueprint("bytejournal", __name__)
    blogs = load_json("bytejournal.json")["blogs"]
    by_username = {blog["username"]: blog for blog in blogs}
    articles = [dict(article, blog=blog) for blog in blogs for article in blog["articles"]]
    articles.sort(key=lambda article: article["date"], reverse=True)

    @bp.get("/")
    def home():
        return render_template("bytejournal/home.html", articles=articles, blogs=blogs)

    @bp.get("/@<username>")
    def blog(username):
        found = by_username.get(username.lower()) or abort(404)
        own = [article for article in articles if article["blog"] is found]
        return render_template("bytejournal/blog.html", blog=found, articles=own)

    @bp.get("/@<username>/about")
    def about(username):
        return render_template("bytejournal/about.html",
                               blog=by_username.get(username.lower()) or abort(404))

    @bp.route("/@<username>/<slug>", methods=["GET", "POST"])
    def article(username, slug):
        found = next((a for a in articles
                      if a["blog"]["username"] == username.lower() and a["slug"] == slug), None)
        if found is None:
            abort(404)
        sealed = found.get("sealed", False)
        if request.method == "POST" and not sealed:
            abort(405)

        flag, wrong = None, False
        if sealed:
            if not settings.require_trail_check:
                flag = settings.flag
            elif request.method == "POST":
                if _same_name(request.form.get("forum_name", ""), FORUM_USERNAME):
                    flag = settings.flag
                else:
                    wrong = True
        return render_template("bytejournal/article.html", blog=found["blog"], article=found,
                               sealed=sealed, flag=flag, wrong=wrong)

    @bp.get("/search")
    def search_page():
        query = request.args.get("q", "").strip()[:100]
        found, exact = search(
            query, articles,
            lambda a: " ".join([a["title"], a["summary"], *a["tags"], *a["body"],
                                a["blog"]["title"], a["blog"]["username"]]))
        found_blogs, _ = search(
            query, blogs, lambda b: " ".join([b["username"], b["title"], b["tagline"], *b["about"]]))
        return render_template("bytejournal/search.html", query=query, articles=found,
                               exact=exact, blogs=found_blogs)

    return bp
