
"""
Production settings for AUTO MARKET.
Optimized for Django deployment on Vercel.
"""

import os

from .settings_base import *  # noqa: F401, F403


# =====================================================
# GENERAL
# =====================================================

DEBUG = False

ALLOWED_HOSTS = [
    "127.0.0.1",
    "auto-market-five-rho.vercel.app",
    ".vercel.app",
]

CSRF_TRUSTED_ORIGINS = [
    "https://auto-market-five-rho.vercel.app",
]

SITE_URL = "https://auto-market-five-rho.vercel.app"


# =====================================================
# SECURITY
# =====================================================

SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
SECURE_REFERRER_POLICY = "same-origin"

USE_TLS = os.environ.get(
    "DJANGO_USE_TLS", "True"
).lower() in ("1", "true", "yes")

if USE_TLS:
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

    SECURE_PROXY_SSL_HEADER = (
        "HTTP_X_FORWARDED_PROTO",
        "https",
    )

    SECURE_HSTS_SECONDS = 31536000
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True


# =====================================================
# SESSION SECURITY
# =====================================================

SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"

CSRF_COOKIE_SAMESITE = "Lax"


# =====================================================
# STATIC FILES
# =====================================================

STATIC_URL = "/static/"

# Keep the STATIC_ROOT value defined in settings_base.py
# if it is already configured there.


# =====================================================
# FILE UPLOAD
# =====================================================

FILE_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024
DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024


# =====================================================
# LOGGING
# =====================================================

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

    "root": {
        "handlers": ["console"],
        "level": "WARNING",
    },

    "loggers": {
        "django": {
            "handlers": ["console"],
            "level": "WARNING",
            "propagate": False,
        },
    },
}
