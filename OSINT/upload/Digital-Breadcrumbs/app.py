"""Digital Breadcrumbs: entry point.

    python app.py            run the challenge (production-ready Waitress server)
    python app.py --debug    run Flask's auto-reloading server while editing content
"""
import sys

from dotenv import load_dotenv

from challenge import create_app
from challenge.config import ConfigError, Settings


def main():
    load_dotenv()
    try:
        settings = Settings.from_env()
    except ConfigError as error:
        sys.exit(f"Configuration problem: {error}")

    app = create_app(settings)
    if "--debug" in sys.argv:
        app.run(host="127.0.0.1", port=settings.port, debug=True)
        return

    from waitress import serve

    print(f"Digital Breadcrumbs is running on port {settings.port} (GitHub mode: {settings.github_mode})")
    print(f"Start here: http://localhost:{settings.port}/chirper/u/byte_ghost")
    serve(app, host=settings.host, port=settings.port, threads=8)


if __name__ == "__main__":
    main()
