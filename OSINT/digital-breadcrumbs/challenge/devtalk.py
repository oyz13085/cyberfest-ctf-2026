"""DevTalk: the fictional developer forum."""
from flask import Blueprint, abort, render_template, request

from .content import load_json, search


def create_blueprint():
    bp = Blueprint("devtalk", __name__)
    data = load_json("devtalk.json")
    users = {user["username"]: user for user in data["users"]}
    categories = {category["key"]: category for category in data["categories"]}

    threads = []
    for thread in data["threads"]:
        posts = [dict(post, author=users[post["user"]], number=number)
                 for number, post in enumerate(thread["posts"], start=1)]
        threads.append(dict(thread, posts=posts, category=categories[thread["category"]],
                            starter=posts[0]["author"], last=posts[-1]))
    threads.sort(key=lambda thread: thread["last"]["at"], reverse=True)
    by_id = {thread["id"]: thread for thread in threads}
    for user in users.values():
        user["post_count"] = sum(post["author"] is user for t in threads for post in t["posts"])

    @bp.get("/")
    def home():
        wanted = request.args.get("category")
        if wanted and wanted not in categories:
            abort(404)
        shown = [t for t in threads if not wanted or t["category"]["key"] == wanted]
        return render_template("devtalk/home.html", threads=shown,
                               categories=data["categories"], current=categories.get(wanted))

    @bp.get("/thread/<int:thread_id>")
    def thread(thread_id):
        return render_template("devtalk/thread.html", thread=by_id.get(thread_id) or abort(404))

    @bp.get("/members")
    def members():
        return render_template("devtalk/members.html", users=data["users"])

    @bp.get("/member/<username>")
    def member(username):
        user = users.get(username.lower()) or abort(404)
        started = [t for t in threads if t["starter"] is user]
        activity = [(t, post) for t in threads for post in t["posts"] if post["author"] is user]
        activity.sort(key=lambda pair: pair[1]["at"], reverse=True)
        return render_template("devtalk/member.html", user=user, started=started, activity=activity)

    @bp.get("/search")
    def search_page():
        query = request.args.get("q", "").strip()[:100]
        found_threads, exact = search(
            query, threads,
            lambda t: t["title"] + " " + " ".join(" ".join(p["body"]) for p in t["posts"]))
        found_users, _ = search(query, data["users"], lambda u: f"{u['username']} {u['about']}")
        return render_template("devtalk/search.html", query=query, threads=found_threads,
                               exact=exact, users=found_users)

    return bp
