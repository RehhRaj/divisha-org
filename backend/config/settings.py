import os
import re
from ipaddress import ip_address
from pathlib import Path
from urllib.parse import urlsplit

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


def env_int(name, default, *, minimum, maximum):
    """Read and validate a bounded integer environment value."""
    value = os.environ.get(name, str(default)).strip()

    if not re.fullmatch(r"[0-9]+", value):
        raise ImproperlyConfigured(
            f"{name} must be an integer."
        )

    try:
        number = int(value)
    except ValueError:
        raise ImproperlyConfigured(
            f"{name} must be a valid integer."
        ) from None

    if not minimum <= number <= maximum:
        raise ImproperlyConfigured(
            f"{name} must be between {minimum} and {maximum}."
        )

    return number


def normalize_domain(value, name):
    """Validate and normalize a configured DNS hostname."""
    hostname = value.strip().lower().removesuffix(".")

    if not hostname or len(hostname) > 253:
        raise ImproperlyConfigured(
            f"{name} must contain a valid hostname."
        )

    labels = hostname.split(".")

    for label in labels:
        if not re.fullmatch(
            r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?",
            label,
        ):
            raise ImproperlyConfigured(
                f"{name} must contain a valid hostname "
                "without a scheme, port, path or wildcard."
            )

    return hostname


def is_domain_or_subdomain(hostname, domain):
    """Match a domain using complete DNS label boundaries."""
    return (
        hostname == domain
        or hostname.endswith(f".{domain}")
    )


def validate_secret_key(value):
    """Reject obviously weak or insecure Django secret keys."""
    if (
        len(value) < 50
        or len(set(value)) < 5
        or value.startswith("django-insecure-")
        or value != value.strip()
    ):
        raise ImproperlyConfigured(
            "DJANGO_SECRET_KEY does not meet "
            "minimum security requirements."
        )

    return value


def validate_host(value, name, *, allow_subdomains=True):
    """Validate a Django host without a scheme, port or path."""
    if not value or value == "*":
        raise ImproperlyConfigured(
            f"{name} contains an invalid host."
        )

    if value.startswith("."):
        if not allow_subdomains:
            raise ImproperlyConfigured(
                f"{name} contains an invalid host."
            )

        hostname = normalize_domain(value[1:], name)
        return f".{hostname}"

    if value.startswith("[") and value.endswith("]"):
        try:
            address = ip_address(value[1:-1])
        except ValueError:
            raise ImproperlyConfigured(
                f"{name} contains an invalid IP address."
            ) from None

        if address.version != 6 or "%" in value:
            raise ImproperlyConfigured(
                f"{name} contains an invalid IPv6 address."
            )

        return f"[{address.compressed}]"

    try:
        address = ip_address(value)
    except ValueError:
        return normalize_domain(value, name)

    if address.version != 4:
        raise ImproperlyConfigured(
            f"{name} requires bracketed IPv6 addresses."
        )

    return str(address)


def validate_csrf_origin(value, *, local):
    """Validate an explicitly configured trusted CSRF origin."""
    name = "DJANGO_CSRF_TRUSTED_ORIGINS"

    if any(
        char.isspace()
        or ord(char) < 32
        or ord(char) == 127
        for char in value
    ):
        raise ImproperlyConfigured(
            f"{name} contains an invalid origin."
        )

    try:
        origin = urlsplit(value)
        port = origin.port
    except ValueError:
        raise ImproperlyConfigured(
            f"{name} contains an invalid origin."
        ) from None

    allowed_schemes = ("http", "https") if local else ("https",)

    if (
        origin.scheme not in allowed_schemes
        or not origin.hostname
        or origin.username is not None
        or origin.password is not None
        or origin.path
        or origin.query
        or origin.fragment
        or "?" in value
        or "#" in value
        or "\\" in value
        or origin.netloc.endswith(":")
        or port == 0
    ):
        raise ImproperlyConfigured(
            f"{name} contains an invalid origin."
        )

    if not re.fullmatch(
        r"(?:\[[0-9A-Fa-f:.]+\]|[A-Za-z0-9.*-]+)"
        r"(?::[0-9]+)?",
        origin.netloc,
    ):
        raise ImproperlyConfigured(
            f"{name} contains an invalid origin authority."
        )

    hostname = origin.hostname

    if hostname.startswith("*."):
        hostname = normalize_domain(hostname[2:], name)
        hostname = f"*.{hostname}"
    elif ":" in hostname:
        hostname = validate_host(
            f"[{hostname}]",
            name,
            allow_subdomains=False,
        )
    else:
        hostname = validate_host(
            hostname,
            name,
            allow_subdomains=False,
        )

    authority = hostname

    if port is not None:
        authority = f"{authority}:{port}"

    return f"{origin.scheme}://{authority}"


# ============================================================
# 2. Application environment
# ============================================================

DIVISHA_LOCAL = env_flag("DIVISHA_LOCAL")

DEBUG = DIVISHA_LOCAL

USE_SQLITE = env_flag("DIVISHA_SQLITE")


# ============================================================
# 3. Secret key
# ============================================================


SECRET_KEY = validate_secret_key(
    required_env("DJANGO_SECRET_KEY")
)

# ============================================================
# 4. Allowed hosts and trusted origins
# ============================================================

if DEBUG:
    configured_hosts = env_list(
        "DJANGO_ALLOWED_HOSTS",
        "localhost,127.0.0.1",
    )
else:
    required_env("DJANGO_ALLOWED_HOSTS")
    configured_hosts = env_list("DJANGO_ALLOWED_HOSTS")

if not configured_hosts:
    raise ImproperlyConfigured(
        "At least one allowed host is required."
    )

ALLOWED_HOSTS = list(
    dict.fromkeys(
        validate_host(value, "DJANGO_ALLOWED_HOSTS")
        for value in configured_hosts
    )
)


CSRF_TRUSTED_ORIGINS = list(
    dict.fromkeys(
        validate_csrf_origin(value, local=DIVISHA_LOCAL)
        for value in env_list(
            "DJANGO_CSRF_TRUSTED_ORIGINS"
        )
    )
)

# ============================================================
# 4A. Platform domains and frontend environment
# ============================================================

DIVISHA_PLATFORM_DOMAIN = normalize_domain(
    required_env("DIVISHA_PLATFORM_DOMAIN"),
    "DIVISHA_PLATFORM_DOMAIN",
)

DIVISHA_PLATFORM_ALIASES = tuple(
    dict.fromkeys(
        normalize_domain(value, "DIVISHA_PLATFORM_ALIASES")
        for value in env_list("DIVISHA_PLATFORM_ALIASES")
    )
)

DIVISHA_LOCAL_DOMAIN = normalize_domain(
    os.environ.get("DIVISHA_LOCAL_DOMAIN", "localhost"),
    "DIVISHA_LOCAL_DOMAIN",
)

if DIVISHA_PLATFORM_DOMAIN in DIVISHA_PLATFORM_ALIASES:
    raise ImproperlyConfigured(
        "Platform aliases must not duplicate the canonical domain."
    )

for hostname in (
    DIVISHA_PLATFORM_DOMAIN,
    *DIVISHA_PLATFORM_ALIASES,
):
    if "." not in hostname:
        raise ImproperlyConfigured(
            "Platform domains and aliases must be "
            "fully qualified hostnames."
        )

    if (
        is_domain_or_subdomain(hostname, "localhost")
        or is_domain_or_subdomain(
            hostname,
            DIVISHA_LOCAL_DOMAIN,
        )
        or is_domain_or_subdomain(
            DIVISHA_LOCAL_DOMAIN,
            hostname,
        )
    ):
        raise ImproperlyConfigured(
            "Platform domains and development domains "
            "must not overlap."
        )


if DIVISHA_LOCAL:

    DIVISHA_FRONTEND_DEV_PORT = env_int(
        "DIVISHA_FRONTEND_DEV_PORT",
        3000,
        minimum=1,
        maximum=65535,
    )

    DIVISHA_FRONTEND_DEV_SCHEME = os.environ.get(
        "DIVISHA_FRONTEND_DEV_SCHEME",
        "http",
    ).strip().lower()

    if DIVISHA_FRONTEND_DEV_SCHEME not in ("http", "https"):
        raise ImproperlyConfigured(
            "DIVISHA_FRONTEND_DEV_SCHEME must be http or https."
        )

    DIVISHA_FRONTEND_DEV_ORIGIN = (
        f"{DIVISHA_FRONTEND_DEV_SCHEME}://"
        f"{DIVISHA_LOCAL_DOMAIN}:"
        f"{DIVISHA_FRONTEND_DEV_PORT}"
    )

else:

    DIVISHA_FRONTEND_DEV_PORT = None
    DIVISHA_FRONTEND_DEV_SCHEME = None
    DIVISHA_FRONTEND_DEV_ORIGIN = None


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
        database_port = str(
            env_int(
                "PGPORT",
                5432,
                minimum=1,
                maximum=65535,
            )
        )
    else:
        database_name = required_env("PGDATABASE")
        database_user = required_env("PGUSER")
        database_password = required_env("PGPASSWORD")
        database_host = required_env("PGHOST")

        required_env("PGPORT")

        database_port = str(
            env_int(
                "PGPORT",
                5432,
                minimum=1,
                maximum=65535,
            )
        )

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
# 11. Transport, session and browser security
# ============================================================

# ------------------------------------------------------------
# 11A. HTTPS and reverse proxy security
# ------------------------------------------------------------

# Hosted HTTPS redirection is managed by the hosting edge.
# Verify the hosting configuration before deployment.
SECURE_SSL_REDIRECT = False

# Do not trust forwarded protocol headers until the proxy's
# header sanitization behaviour has been verified.
SECURE_PROXY_SSL_HEADER = None

USE_X_FORWARDED_HOST = False

USE_X_FORWARDED_PORT = False


# ------------------------------------------------------------
# 11B. HTTP Strict Transport Security
# ------------------------------------------------------------

# Enable HSTS only after HTTPS enforcement and certificate
# coverage have been verified in the hosted environment.
SECURE_HSTS_SECONDS = 0

SECURE_HSTS_INCLUDE_SUBDOMAINS = False

SECURE_HSTS_PRELOAD = False


# ------------------------------------------------------------
# 11C. Session cookie security
# ------------------------------------------------------------

SESSION_COOKIE_SECURE = not DEBUG

SESSION_COOKIE_HTTPONLY = True

SESSION_COOKIE_SAMESITE = "Lax"

# Keep session cookies restricted to the issuing host.
SESSION_COOKIE_DOMAIN = None

SESSION_COOKIE_PATH = "/"


# ------------------------------------------------------------
# 11D. CSRF cookie security
# ------------------------------------------------------------

CSRF_COOKIE_SECURE = not DEBUG

# Preserve compatibility with Django's existing CSRF handling.
CSRF_COOKIE_HTTPONLY = False

CSRF_COOKIE_SAMESITE = "Lax"

CSRF_COOKIE_DOMAIN = None

CSRF_COOKIE_PATH = "/"


# ------------------------------------------------------------
# 11E. Browser security headers
# ------------------------------------------------------------

SECURE_CONTENT_TYPE_NOSNIFF = True

SECURE_REFERRER_POLICY = "same-origin"

SECURE_CROSS_ORIGIN_OPENER_POLICY = "same-origin"

X_FRAME_OPTIONS = "DENY"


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
