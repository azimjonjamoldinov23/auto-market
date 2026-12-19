
"""
Base Django settings for AUTO MARKET.

Architecture:
- Django backend
- HTML templates
- Static and media files
- SQLite for local development
- PostgreSQL for production
"""

import os
from pathlib import Path


# =====================================================
# PROJECT PATHS
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent


# =====================================================
# ENVIRONMENT VARIABLES
# =====================================================

env_path = BASE_DIR / ".env"

try:
    from dotenv import load_dotenv

    if env_path.exists():
        load_dotenv(env_path)

except ImportError:
    if env_path.exists():
        for raw_line in env_path.read_text(
            encoding="utf-8"
        ).splitlines():

            line = raw_line.strip()

            if not line or line.startswith("#") or "=" not in line:
                continue

            key, val = line.split("=", 1)

            os.environ.setdefault(
                key.strip(),
                val.strip().strip('"').strip("'"),
            )


# =====================================================
# SECURITY
# =====================================================

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")

if not SECRET_KEY:
    SECRET_KEY = (
        "django-insecure-auto-market-local-development-only"
    )

DEBUG = os.environ.get(
    "DJANGO_DEBUG", "False"
).lower() in ("1", "true", "yes")


# =====================================================
# HOST CONFIGURATION
# =====================================================

_default_hosts = "127.0.0.1,testserver"

ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get(
        "DJANGO_ALLOWED_HOSTS",
        _default_hosts,
    ).split(",")
    if host.strip()
]

CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in os.environ.get(
        "CSRF_TRUSTED_ORIGINS",
        "http://127.0.0.1:8000",
    ).split(",")
    if origin.strip()
]


# =====================================================
# SITE CONFIGURATION
# =====================================================

SITE_URL = os.environ.get(
    "SITE_URL",
    "http://127.0.0.1:8000",
).rstrip("/")

SITE_NAME = os.environ.get(
    "SITE_NAME",
    "AUTO MARKET",
)


# =====================================================
# WHITENOISE
# =====================================================

try:
    import whitenoise  # noqa: F401

    HAS_WHITENOISE = True

except ImportError:
    HAS_WHITENOISE = False


# =====================================================
# APPLICATIONS
# =====================================================

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sitemaps",
    "django.contrib.humanize",

    # AUTO MARKET applications
    "apps.core.apps.CoreConfig",
    "apps.accounts.apps.AccountsConfig",
    "apps.catalog.apps.CatalogConfig",
    "apps.cart.apps.CartConfig",
    "apps.orders.apps.OrdersConfig",
    "apps.reviews.apps.ReviewsConfig",
    "apps.favorites.apps.FavoritesConfig",
    "apps.coupons.apps.CouponsConfig",
]


# =====================================================
# MIDDLEWARE
# =====================================================

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
]

if HAS_WHITENOISE:
    MIDDLEWARE.append(
        "whitenoise.middleware.WhiteNoiseMiddleware"
    )

MIDDLEWARE += [
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]


# =====================================================
# URL CONFIGURATION
# =====================================================

ROOT_URLCONF = "config.urls"

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"


# =====================================================
# TEMPLATES
# =====================================================

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",

        "DIRS": [
            BASE_DIR / "templates",
        ],

        "APP_DIRS": True,

        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",

                "apps.core.context_processors.site_context",
                "apps.cart.context_processors.cart_context",
                "apps.favorites.context_processors.favorites_context",
            ],
        },
    },
]


# =====================================================
# DATABASE
# =====================================================

DATABASE_URL = os.environ.get(
    "DATABASE_URL", ""
).strip()

if DATABASE_URL:

    try:
        import dj_database_url

        DATABASES = {
            "default": dj_database_url.parse(
                DATABASE_URL,
                conn_max_age=60,
                conn_health_checks=True,
                ssl_require=not DEBUG,
            )
        }

    except ImportError as exc:
        raise RuntimeError(
            "DATABASE_URL mavjud, lekin dj-database-url o'rnatilmagan."
        ) from exc

else:

    # Vercel production and preview deployments must always use persistent PostgreSQL.
    # Never silently fall back to an ephemeral SQLite file on a serverless runtime.
    if os.environ.get("VERCEL") == "1" or os.environ.get("VERCEL_ENV"):
        raise RuntimeError(
            "DATABASE_URL must be configured for every Vercel deployment."
        )

    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
            "OPTIONS": {
                "timeout": 20,
            },
        }
    }


# =====================================================
# AUTHENTICATION
# =====================================================

AUTH_USER_MODEL = "accounts.User"

LOGIN_URL = "accounts:login"
LOGIN_REDIRECT_URL = "accounts:profile"
LOGOUT_REDIRECT_URL = "core:home"

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "UserAttributeSimilarityValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "MinimumLengthValidator"
        ),
        "OPTIONS": {
            "min_length": 8,
        },
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "CommonPasswordValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "NumericPasswordValidator"
        ),
    },
]


# =====================================================
# LANGUAGE AND TIME
# =====================================================

LANGUAGE_CODE = "uz"

TIME_ZONE = "Asia/Tashkent"

USE_I18N = True
USE_TZ = True


# =====================================================
# STATIC FILES
# =====================================================

STATIC_URL = "/static/"

STATICFILES_DIRS = [
    BASE_DIR / "static",
]

STATIC_ROOT = BASE_DIR / "staticfiles"


# =====================================================
# MEDIA FILES
# =====================================================

MEDIA_URL = "/media/"

MEDIA_ROOT = BASE_DIR / "media"


# =====================================================
# STORAGE
# =====================================================

STORAGES = {
    "default": {
        "BACKEND": (
            "django.core.files.storage.FileSystemStorage"
        ),
    },

    "staticfiles": {
        "BACKEND": (
            "whitenoise.storage.CompressedManifestStaticFilesStorage"
            if HAS_WHITENOISE and not DEBUG
            else "django.contrib.staticfiles.storage.StaticFilesStorage"
        ),
    },
}


# =====================================================
# DEFAULT MODEL FIELD
# =====================================================

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# =====================================================
# CACHE
# =====================================================

CACHES = {
    "default": {
        "BACKEND": (
            "django.core.cache.backends.locmem.LocMemCache"
        ),
        "LOCATION": "auto-market-cache",
        "TIMEOUT": 300,
    }
}


# =====================================================
# SESSION SECURITY
# =====================================================

SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"
SESSION_COOKIE_AGE = 60 * 60 * 24 * 30

CSRF_COOKIE_HTTPONLY = False
CSRF_COOKIE_SAMESITE = "Lax"


# =====================================================
# FILE UPLOAD LIMITS
# =====================================================

FILE_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024

DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024

ALLOWED_IMAGE_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".webp",
}

MAX_IMAGE_UPLOAD_SIZE = 5 * 1024 * 1024


# =====================================================
# CATALOG AND ORDERS
# =====================================================

CATALOG_PAGE_SIZE = 16

ORDER_NUMBER_PREFIX = "AM"
