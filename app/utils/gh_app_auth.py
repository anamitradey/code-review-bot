# app/utils/gh_app_auth.py
from pathlib import Path

from githubkit import GitHub, AppInstallationAuthStrategy

from app.config import get_settings


def _load_credentials() -> tuple[str, str]:
    """Read the GitHub App ID and private key lazily.

    Raises a clear error (instead of KeyError at import time) when the app is
    run without GitHub credentials configured — e.g. dashboard-only use.
    """
    settings = get_settings()
    if not settings.APP_ID or not settings.PRIVATE_KEY_PATH:
        raise RuntimeError(
            "GitHub App not configured: set APP_ID and PRIVATE_KEY_PATH in the "
            "environment / .env to enable webhook reviews."
        )
    private_key = Path(settings.PRIVATE_KEY_PATH).read_text()
    return settings.APP_ID, private_key


def get_installation_client(installation_id: int) -> GitHub:
    """
    Return a GitHub client authenticated as THIS installation
    (1-hour installation token under the hood).
    """
    app_id, private_key = _load_credentials()
    return GitHub(
        AppInstallationAuthStrategy(
            app_id,
            private_key,
            installation_id,
        )
    )
