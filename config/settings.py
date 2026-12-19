"""
Settings selector for AUTO MARKET.

Vercel deployments always load production settings. Local development
continues to use settings_dev.py unless DJANGO_ENV explicitly overrides it.
"""
import os

IS_VERCEL = os.environ.get("VERCEL") == "1" or bool(os.environ.get("VERCEL_ENV"))
env = "prod" if IS_VERCEL else os.environ.get("DJANGO_ENV", "dev").lower()

if env in ("prod", "production"):
    from .settings_prod import *  # noqa: F401, F403
else:
    from .settings_dev import *  # noqa: F401, F403
