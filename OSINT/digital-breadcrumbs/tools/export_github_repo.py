"""Build a real Git repository from data/github, ready for you to publish.

    python tools/export_github_repo.py

It writes build/cyberfest-archive with the same files, commit messages and dates
as the local GitHub-style site. Nothing is uploaded. See README.md for publishing.
"""
import argparse
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from challenge.repository import load_repositories  # noqa: E402

TARGET = ("ghostbyte-labs", "cyberfest-archive")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--output", type=Path, default=ROOT / "build" / TARGET[1])
    parser.add_argument("--author-name", default="Ghost Byte")
    parser.add_argument("--author-email", default="ghostbyte@example.invalid",
                        help="shown publicly in the commit history, so never use a personal address")
    args = parser.parse_args()

    output = args.output.resolve()
    if output.exists() and any(output.iterdir()):
        sys.exit(f"{output} already exists and is not empty. Move or delete it, then run this again.")
    output.mkdir(parents=True, exist_ok=True)

    # Ignore the organizer's own Git settings so no real name, hook or signature leaks in.
    env = dict(os.environ, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1",
               GIT_AUTHOR_NAME=args.author_name, GIT_AUTHOR_EMAIL=args.author_email,
               GIT_COMMITTER_NAME=args.author_name, GIT_COMMITTER_EMAIL=args.author_email)

    def git(*command, date=None):
        dated = dict(env, GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date) if date else env
        subprocess.run(["git", *command], cwd=output, env=dated, check=True, stdout=subprocess.DEVNULL)

    repo = next(r for r in load_repositories() if (r.owner, r.name) == TARGET)
    git("init", "--initial-branch=main")
    for commit in repo.commits:
        for path, text in commit.changed.items():
            file = output / path
            if text is None:
                file.unlink()
            else:
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(text, encoding="utf-8", newline="\n")
        git("add", "--all")
        message = ["-m", commit.message] + (["-m", commit.body] if commit.body else [])
        git("commit", *message, date=commit.date)

    print(f"Created {output} with {len(repo.commits)} commits. Nothing has been uploaded.")
    print(f"Repository description to paste on GitHub:\n  {repo.description}")
    print(f"Topics: {', '.join(repo.topics)}")


if __name__ == "__main__":
    main()
