"""All organizer-facing settings, read from environment variables or .env."""
import os
import re
from dataclasses import dataclass

LOCAL_GITHUB_REPO = "cyberfest-archive"


class ConfigError(ValueError):
    pass


def _flag(name, default):
    value = os.environ.get(name, "").strip().lower()
    if not value:
        return default
    if value in ("1", "true", "yes", "on"):
        return True
    if value in ("0", "false", "no", "off"):
        return False
    raise ConfigError(f"{name} must be true or false, not '{value}'.")


@dataclass(frozen=True)
class Settings:
    flag: str
    github_mode: str = "local"
    github_repo: str = LOCAL_GITHUB_REPO
    require_trail_check: bool = True
    trust_proxy: bool = False
    host: str = "0.0.0.0"
    port: int = 8000

    def __post_init__(self):
        if not re.fullmatch(r"CF26\{[^{}\s]+\}", self.flag):
            raise ConfigError(
                "CTF_FLAG is missing or is not in the form CF26{...}. "
                "Copy .env.example to .env and set it there."
            )
        if self.github_mode not in ("local", "external"):
            raise ConfigError("GITHUB_MODE must be 'local' or 'external'.")
        if not re.fullmatch(r"[A-Za-z0-9._-]+", self.github_repo):
            raise ConfigError(f"'{self.github_repo}' is not a valid GitHub repository name.")

    @classmethod
    def from_env(cls):
        mode = os.environ.get("GITHUB_MODE", "").strip().lower() or "local"
        repo = LOCAL_GITHUB_REPO
        if mode == "external":
            repo = os.environ.get("GITHUB_EXTERNAL_REPO", "").strip() or LOCAL_GITHUB_REPO
        try:
            port = int(os.environ.get("PORT", "").strip() or 8000)
        except ValueError:
            raise ConfigError("PORT must be a number.") from None
        return cls(
            flag=os.environ.get("CTF_FLAG", "").strip(),
            github_mode=mode,
            github_repo=repo,
            require_trail_check=_flag("REQUIRE_TRAIL_CHECK", True),
            trust_proxy=_flag("TRUST_PROXY", False),
            host=os.environ.get("HOST", "").strip() or "0.0.0.0",
            port=port,
        )
