"""
Production settings for AUTO MARKET on Vercel.
"""
import os
from urllib.parse import urlparse

from .settings_base import *  # noqa: F401, F403

DEBUG = False

# Never use the development fallback SECRET_KEY in production.
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "").strip()
if not SECRET_KEY:
    raise RuntimeError("DJANGO_SECRET_KEY must be configured in Vercel Production environment.")

# Vercel assigns changing deployment hostnames. Accept Vercel hosts and
# optionally explicit hostnames supplied by the project environment.
_default_hosts = [".vercel.app"]
_extra_hosts = os.environ.get("DJANGO_ALLOWED_HOSTS", "")
ALLOWED_HOSTS = list(dict.fromkeys(
    _default_hosts + [host.strip() for host in _extra_hosts.split(",") if host.strip()]
))

SITE_URL = os.environ.get("SITE_URL", "https://auto-market-jamoldinov.vercel.app").rstrip("/")
_site_host = urlparse(SITE_URL).hostname
if _site_host and _site_host not in ALLOWED_HOSTS:
    ALLOWED_HOSTS.append(_site_host)

# Django expects origins (scheme + host), not bare hostnames.
_origins = {"https://*.vercel.app", SITE_URL}
_extra_origins = os.environ.get("CSRF_TRUSTED_ORIGINS", "")
_origins.update(origin.strip().rstrip("/") for origin in _extra_origins.split(",") if origin.strip())
CSRF_TRUSTED_ORIGINS = sorted(_origins)

SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
SECURE_REFERRER_POLICY = "same-origin"

SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
CSRF_COOKIE_SAMESITE = "Lax"

FILE_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024
DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "[{levelname}] {asctime} {module}: {message}",
            "style": "{",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "verbose",
        },
    },
    "root": {"handlers": ["console"], "level": "WARNING"},
    "loggers": {
        "django": {
            "handlers": ["console"],
            "level": "WARNING",
            "propagate": False,
        },
    },
}
