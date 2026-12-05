import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured


BASE_DIR = Path(__file__).resolve().parent.parent


# ============================================================
# 1. Environment configuration helpers
# ============================================================

def required_env(name):
    """Read a mandatory environment variable."""
    value = os.environ.get(name, "")

    if not value.strip():
        raise ImproperlyConfigured(
            f"Required environment variable {name} is missing or empty."
        )

    return value


def env_flag(name, default="0"):
    """Read a boolean environment variable using 0 or 1."""
    value = os.environ.get(name, default).strip()

    if value not in ("0", "1"):
        raise ImproperlyConfigured(
            f"{name} must be either 0 or 1."
        )

    return value == "1"


def env_list(name, default=""):
    """Read comma-separated environment values."""
    return [
        value.strip()
        for value in os.environ.get(name, default).split(",")
        if value.strip()
    ]


# ============================================================
# 2. Application environment
# ============================================================

DEBUG = env_flag("DIVISHA_LOCAL")
USE_SQLITE = env_flag("DIVISHA_SQLITE")


# ============================================================
# 3. Secret key
# ============================================================

SECRET_KEY = required_env("DJANGO_SECRET_KEY")

if SECRET_KEY == "django-insecure-divisha-local-only":
    raise ImproperlyConfigured(
        "The legacy hardcoded development secret is no longer allowed."
    )


# ============================================================
# 4. Allowed hosts and trusted origins
# ============================================================

if DEBUG:
    ALLOWED_HOSTS = env_list(
        "DJANGO_ALLOWED_HOSTS",
        "localhost,127.0.0.1",
    )
else:
    required_env("DJANGO_ALLOWED_HOSTS")
    ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS")

    if not ALLOWED_HOSTS:
        raise ImproperlyConfigured(
            "Production requires at least one allowed host."
        )

    if "*" in ALLOWED_HOSTS:
        raise ImproperlyConfigured(
            "Wildcard ALLOWED_HOSTS is not permitted in production."
        )


CSRF_TRUSTED_ORIGINS = env_list(
    "DJANGO_CSRF_TRUSTED_ORIGINS"
)


# ============================================================
# 5. Installed applications
# ============================================================

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "tenancy",
    "kernel",
    "websites",
]


# ============================================================
# 6. Middleware
# ============================================================

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "kernel.middleware.request_id",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]


# ============================================================
# 7. URL and WSGI configuration
# ============================================================

ROOT_URLCONF = "config.urls"

WSGI_APPLICATION = "config.wsgi.application"


# ============================================================
# 8. Django templates
# ============================================================

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]


# ============================================================
# 9. Database configuration
# ============================================================

if USE_SQLITE:

    if DEBUG:
        sqlite_path = Path(
            os.environ.get("DIVISHA_SQLITE_PATH")
            or BASE_DIR / "db.sqlite3"
        )
    else:
        sqlite_path = Path(
            required_env("DIVISHA_SQLITE_PATH")
        )

        if not sqlite_path.is_absolute():
            raise ImproperlyConfigured(
                "Production SQLite database path must be absolute."
            )

        if not sqlite_path.is_file():
            raise ImproperlyConfigured(
                "Production SQLite database file does not exist."
            )

    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": sqlite_path,
        },
    }

else:

    if DEBUG:
        database_name = os.environ.get("PGDATABASE", "divisha")
        database_user = os.environ.get("PGUSER", "divisha")
        database_password = os.environ.get("PGPASSWORD", "")
        database_host = os.environ.get("PGHOST", "127.0.0.1")
        database_port = os.environ.get("PGPORT", "5432")

    else:
        database_name = required_env("PGDATABASE")
        database_user = required_env("PGUSER")
        database_password = required_env("PGPASSWORD")
        database_host = required_env("PGHOST")
        database_port = required_env("PGPORT")

    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": database_name,
            "USER": database_user,
            "PASSWORD": database_password,
            "HOST": database_host,
            "PORT": database_port,
        },
    }


# ============================================================
# 10. Static files
# ============================================================

STATIC_URL = "/static/"

STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# ============================================================
# 11. Session and CSRF security
# ============================================================

SESSION_COOKIE_SECURE = not DEBUG

CSRF_COOKIE_SECURE = not DEBUG


# ============================================================
# 12. Authentication routes
# ============================================================

LOGIN_URL = "panel-login"

LOGIN_REDIRECT_URL = "panel-index"


# ============================================================
# 13. Password validation
# ============================================================

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "MinimumLengthValidator"
        ),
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
            "UserAttributeSimilarityValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "NumericPasswordValidator"
        ),
    },
]


# ============================================================
# 14. Application logging
# ============================================================

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,

    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
        },
    },

    "loggers": {
        "divisha.requests": {
            "handlers": ["console"],
            "level": "INFO",
            "propagate": False,
        },
    },
}
