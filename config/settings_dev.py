
"""
Development settings for AUTO MARKET.
Local development: http://127.0.0.1:8000/
"""

from .settings_base import *  # noqa: F401, F403


# =====================================================
# DEVELOPMENT MODE
# =====================================================

DEBUG = True


# =====================================================
# ALLOWED HOSTS
# =====================================================

ALLOWED_HOSTS = [
    "127.0.0.1",
    "testserver",
]


# =====================================================
# CSRF
# =====================================================

CSRF_TRUSTED_ORIGINS = [
    "http://127.0.0.1:8000",
]


# =====================================================
# LOCAL SITE URL
# =====================================================

SITE_URL = "http://127.0.0.1:8000"


# =====================================================
# STATIC FILES
# =====================================================

STORAGES = {
    **STORAGES,
    "staticfiles": {
        "BACKEND": (
            "django.contrib.staticfiles.storage.StaticFilesStorage"
        ),
    },
}


# =====================================================
# EMAIL
# =====================================================

EMAIL_BACKEND = (
    "django.core.mail.backends.console.EmailBackend"
)


# =====================================================
# SECURITY (LOCAL DEVELOPMENT)
# =====================================================

SECURE_SSL_REDIRECT = False
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
