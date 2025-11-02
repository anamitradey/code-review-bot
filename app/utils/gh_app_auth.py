# app/utils/gh_app_auth.py
import os
from githubkit import GitHub, AppAuthStrategy, AppInstallationAuthStrategy

_APP_ID      = os.environ["APP_ID"]
_PRIVATE_KEY = os.environ["PRIVATE_KEY_PEM"]

# 1️⃣ this client speaks as *the app itself* (JWT)
_gh_app = GitHub(AppAuthStrategy(_APP_ID, _PRIVATE_KEY))


def get_installation_client(installation_id: int) -> GitHub:
    """
    Return a GitHub client authenticated as THIS installation
    (1-hour installation token under the hood).
    """
    return GitHub(
        AppInstallationAuthStrategy(
            _APP_ID,
            _PRIVATE_KEY,
            installation_id,
        )
    )
