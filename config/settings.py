"""
Settings selector for AUTO MARKET.
Uses DJANGO_ENV=prod for production settings, otherwise development settings.
"""
import os

env = os.environ.get("DJANGO_ENV", "dev").lower()
if env == "prod" or env == "production":
    from .settings_prod import *  # noqa: F401, F403
else:
    from .settings_dev import *  # noqa: F401, F403
