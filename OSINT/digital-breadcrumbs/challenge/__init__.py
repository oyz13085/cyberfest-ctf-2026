"""Application factory for the Digital Breadcrumbs challenge."""
from datetime import datetime

from flask import Flask, render_template, request, url_for
from werkzeug.middleware.proxy_fix import ProxyFix

from . import bytejournal, chirper, devtalk, github
from .content import load_json
from .config import Settings


def create_app(settings: Settings):
    app = Flask(__name__, template_folder="../templates", static_folder="../static")
    app.config["SETTINGS"] = settings
    app.jinja_env.trim_blocks = True
    app.jinja_env.lstrip_blocks = True
    if settings.trust_proxy:
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)

    sites = load_json("sites.json")

    app.register_blueprint(chirper.create_blueprint(settings), url_prefix="/chirper")
    app.register_blueprint(github.create_blueprint(settings), url_prefix="/github")
    app.register_blueprint(devtalk.create_blueprint(), url_prefix="/devtalk")
    app.register_blueprint(bytejournal.create_blueprint(settings), url_prefix="/bytejournal")

    @app.get("/")
    def directory():
        def site_url(site):
            if site["key"] == "github" and settings.github_mode == "external":
                return "https://github.com/"
            return url_for(f"{site['key']}.home")

        return render_template("directory.html", sites=[dict(s, url=site_url(s)) for s in sites])

    @app.get("/healthz")
    def healthz():
        return {"status": "ok"}

    @app.get("/robots.txt")
    def robots():
        return "User-agent: *\nDisallow: /\n", 200, {"Content-Type": "text/plain"}

    @app.errorhandler(404)
    @app.errorhandler(405)
    def not_found(error):
        return render_template("error.html"), error.code

    @app.template_filter("day")
    def day(value):
        moment = datetime.fromisoformat(value)
        return f"{moment.day} {moment:%b %Y}"

    @app.template_filter("moment")
    def moment(value):
        parsed = datetime.fromisoformat(value)
        return f"{parsed.day} {parsed:%b %Y}, {parsed:%H:%M}"

    @app.after_request
    def security_headers(response):
        response.headers["Content-Security-Policy"] = (
            "default-src 'none'; style-src 'self'; img-src 'self' data:; "
            "form-action 'self'; base-uri 'none'; frame-ancestors 'self'"
        )
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        if request.endpoint != "static":
            response.headers["Cache-Control"] = "no-store"
        return response

    return app
