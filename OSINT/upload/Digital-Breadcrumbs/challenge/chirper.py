"""Chirper: the fictional social network where the investigation starts."""
from flask import Blueprint, abort, render_template, request

from .content import load_json, search


def create_blueprint(settings):
    bp = Blueprint("chirper", __name__)
    data = load_json("chirper.json", {"%REPO%": settings.github_repo})
    users = {user["username"]: user for user in data["users"]}
    posts = sorted(
        (dict(post, author=users[post["user"]]) for post in data["posts"]),
        key=lambda post: post["at"],
        reverse=True,
    )

    @bp.context_processor
    def sidebar():
        return {"people": data["users"]}

    @bp.get("/")
    def home():
        return render_template("chirper/home.html", posts=posts)

    @bp.get("/u/<username>")
    def profile(username):
        user = users.get(username.lower()) or abort(404)
        own = [post for post in posts if post["author"] is user]
        own.sort(key=lambda post: not post.get("pinned", False))  # stable: pinned first
        return render_template("chirper/profile.html", user=user, posts=own)

    @bp.get("/search")
    def search_page():
        query = request.args.get("q", "").strip()[:100]
        found_users, users_exact = search(
            query, data["users"], lambda u: f"{u['username']} {u['name']} {u['bio']}")
        found_posts, posts_exact = search(query, posts, lambda p: p["text"])
        return render_template("chirper/search.html", query=query, users=found_users,
                               users_exact=users_exact, posts=found_posts, posts_exact=posts_exact)

    return bp
