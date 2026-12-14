
import json
import secrets
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from django.test import SimpleTestCase


BACKEND_DIR = Path(__file__).resolve().parent.parent


# ============================================================
# 1. Isolated settings test infrastructure
# ============================================================

class SettingsTestBase(SimpleTestCase):

    def build_environment(self, *, hosted=False):
        """Build an isolated environment using test-only credentials."""

        environment = {
            "DJANGO_SETTINGS_MODULE": "config.settings",
            "DJANGO_SECRET_KEY": secrets.token_urlsafe(64),

            "DIVISHA_LOCAL": "0" if hosted else "1",
            "DIVISHA_SQLITE": "0",

            "DJANGO_ALLOWED_HOSTS": (
                "example.org"
                if hosted
                else "localhost,127.0.0.1"
            ),

            "DJANGO_CSRF_TRUSTED_ORIGINS": (
                "https://example.org"
                if hosted
                else "http://localhost:3000"
            ),

            "DIVISHA_PLATFORM_DOMAIN": "example.org",
            "DIVISHA_PLATFORM_ALIASES": "www.example.org",
            "DIVISHA_LOCAL_DOMAIN": "localhost",

            "DIVISHA_FRONTEND_DEV_PORT": "3000",
            "DIVISHA_FRONTEND_DEV_SCHEME": "http",

            "PGDATABASE": "verification_only",
            "PGUSER": "verification_only",
            "PGPASSWORD": "test-only-password",
            "PGHOST": "127.0.0.1",
            "PGPORT": "5432",
        }

        return environment

    def run_settings(
        self,
        *,
        hosted=False,
        overrides=None,
        remove=(),
        code="import config.settings",
    ):
        """Import settings in a fresh Python process."""

        environment = self.build_environment(hosted=hosted)

        if overrides:
            environment.update(overrides)

        for name in remove:
            environment.pop(name, None)

        return subprocess.run(
            [sys.executable, "-c", code],
            cwd=BACKEND_DIR,
            env=environment,
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )

    def assert_configuration_valid(self, **kwargs):
        result = self.run_settings(**kwargs)

        self.assertEqual(
            result.returncode,
            0,
            "Expected configuration to be accepted.",
        )

        return result

    def assert_configuration_invalid(
        self,
        expected_message,
        **kwargs,
    ):
        result = self.run_settings(**kwargs)

        self.assertNotEqual(
            result.returncode,
            0,
            "Invalid configuration was accepted.",
        )

        error_lines = result.stderr.strip().splitlines()

        self.assertTrue(
            error_lines,
            "Expected a configuration error.",
        )

        final_error = error_lines[-1]

        self.assertTrue(
            final_error.startswith(
                "django.core.exceptions.ImproperlyConfigured:"
            ),
            "Expected ImproperlyConfigured, not an unrelated error.",
        )

        self.assertTrue(
            expected_message in final_error,
            f"Expected configuration error for {expected_message}.",
        )

    def read_settings(self, *names, **kwargs):
        """Read selected non-sensitive effective settings."""

        code = (
            "import json\n"
            "from config import settings\n"
            f"names = {names!r}\n"
            "print(json.dumps({"
            "name: getattr(settings, name) "
            "for name in names"
            "}, default=str))"
        )

        result = self.assert_configuration_valid(
            code=code,
            **kwargs,
        )

        return json.loads(result.stdout)


# ============================================================
# 2. Environment flags
# ============================================================

class EnvironmentFlagTests(SettingsTestBase):

    def test_valid_local_configuration(self):
        self.assert_configuration_valid()

    def test_valid_hosted_configuration(self):
        self.assert_configuration_valid(hosted=True)

    def test_local_debug_enabled(self):
        values = self.read_settings("DEBUG")

        self.assertIs(values["DEBUG"], True)

    def test_hosted_debug_disabled(self):
        values = self.read_settings("DEBUG", hosted=True)

        self.assertIs(values["DEBUG"], False)

    def test_invalid_local_flag_rejected(self):
        self.assert_configuration_invalid(
            "DIVISHA_LOCAL",
            overrides={"DIVISHA_LOCAL": "yes"},
        )

    def test_invalid_sqlite_flag_rejected(self):
        self.assert_configuration_invalid(
            "DIVISHA_SQLITE",
            overrides={"DIVISHA_SQLITE": "yes"},
        )


# ============================================================
# 3. Secret key validation
# ============================================================

class SecretKeyTests(SettingsTestBase):

    def test_missing_secret_key_rejected(self):
        self.assert_configuration_invalid(
            "DJANGO_SECRET_KEY",
            remove=("DJANGO_SECRET_KEY",),
        )

    def test_empty_secret_key_rejected(self):
        self.assert_configuration_invalid(
            "DJANGO_SECRET_KEY",
            overrides={"DJANGO_SECRET_KEY": ""},
        )

    def test_short_secret_key_rejected(self):
        self.assert_configuration_invalid(
            "DJANGO_SECRET_KEY",
            overrides={"DJANGO_SECRET_KEY": "short-key"},
        )

    def test_low_diversity_secret_key_rejected(self):
        self.assert_configuration_invalid(
            "DJANGO_SECRET_KEY",
            overrides={"DJANGO_SECRET_KEY": "a" * 64},
        )

    def test_insecure_secret_prefix_rejected(self):
        self.assert_configuration_invalid(
            "DJANGO_SECRET_KEY",
            overrides={
                "DJANGO_SECRET_KEY": (
                    "django-insecure-" + secrets.token_urlsafe(64)
                )
            },
        )

    def test_secret_key_with_trailing_whitespace_rejected(self):
        self.assert_configuration_invalid(
            "DJANGO_SECRET_KEY",
            overrides={
                "DJANGO_SECRET_KEY": secrets.token_urlsafe(64) + " "
            },
        )

    def test_valid_generated_secret_key_accepted(self):
        self.assert_configuration_valid(
            overrides={
                "DJANGO_SECRET_KEY": secrets.token_urlsafe(64)
            },
        )

    def test_missing_hosted_secret_key_rejected(self):
        self.assert_configuration_invalid(
            "DJANGO_SECRET_KEY",
            hosted=True,
            remove=("DJANGO_SECRET_KEY",),
        )


# ============================================================
# 4. Allowed hosts validation
# ============================================================

class AllowedHostTests(SettingsTestBase):

    def test_missing_hosted_allowed_hosts_rejected(self):
        self.assert_configuration_invalid(
            "DJANGO_ALLOWED_HOSTS",
            hosted=True,
            remove=("DJANGO_ALLOWED_HOSTS",),
        )

    def test_empty_allowed_hosts_rejected(self):
        self.assert_configuration_invalid(
            "At least one allowed host",
            overrides={"DJANGO_ALLOWED_HOSTS": ""},
        )

    def test_unrestricted_wildcard_rejected(self):
        self.assert_configuration_invalid(
            "DJANGO_ALLOWED_HOSTS",
            overrides={"DJANGO_ALLOWED_HOSTS": "*"},
        )

    def test_host_with_scheme_rejected(self):
        self.assert_configuration_invalid(
            "DJANGO_ALLOWED_HOSTS",
            overrides={
                "DJANGO_ALLOWED_HOSTS": "https://example.org"
            },
        )

    def test_host_with_port_rejected(self):
        self.assert_configuration_invalid(
            "DJANGO_ALLOWED_HOSTS",
            overrides={
                "DJANGO_ALLOWED_HOSTS": "example.org:443"
            },
        )

    def test_host_with_path_rejected(self):
        self.assert_configuration_invalid(
            "DJANGO_ALLOWED_HOSTS",
            overrides={
                "DJANGO_ALLOWED_HOSTS": "example.org/login"
            },
        )

    def test_malformed_dns_hostname_rejected(self):
        self.assert_configuration_invalid(
            "DJANGO_ALLOWED_HOSTS",
            overrides={
                "DJANGO_ALLOWED_HOSTS": "-invalid.example.org"
            },
        )

    def test_valid_subdomain_pattern_accepted(self):
        values = self.read_settings(
            "ALLOWED_HOSTS",
            overrides={
                "DJANGO_ALLOWED_HOSTS": ".example.org"
            },
        )

        self.assertEqual(
            values["ALLOWED_HOSTS"],
            [".example.org"],
        )

    def test_valid_ipv4_and_ipv6_hosts_accepted(self):
        values = self.read_settings(
            "ALLOWED_HOSTS",
            overrides={
                "DJANGO_ALLOWED_HOSTS": "127.0.0.1,[::1]"
            },
        )

        self.assertEqual(
            values["ALLOWED_HOSTS"],
            ["127.0.0.1", "[::1]"],
        )

    def test_unbracketed_ipv6_rejected(self):
        self.assert_configuration_invalid(
            "DJANGO_ALLOWED_HOSTS",
            overrides={"DJANGO_ALLOWED_HOSTS": "::1"},
        )

    def test_duplicate_hosts_removed(self):
        values = self.read_settings(
            "ALLOWED_HOSTS",
            overrides={
                "DJANGO_ALLOWED_HOSTS": (
                    "EXAMPLE.ORG,example.org,example.org"
                )
            },
        )

        self.assertEqual(
            values["ALLOWED_HOSTS"],
            ["example.org"],
        )


# ============================================================
# 5. CSRF trusted origin validation
# ============================================================

class CsrfOriginTests(SettingsTestBase):

    def test_valid_local_http_origin_accepted(self):
        values = self.read_settings("CSRF_TRUSTED_ORIGINS")

        self.assertEqual(
            values["CSRF_TRUSTED_ORIGINS"],
            ["http://localhost:3000"],
        )

    def test_valid_hosted_https_origin_accepted(self):
        values = self.read_settings(
            "CSRF_TRUSTED_ORIGINS",
            hosted=True,
        )

        self.assertEqual(
            values["CSRF_TRUSTED_ORIGINS"],
            ["https://example.org"],
        )

    def test_missing_origin_scheme_rejected(self):
        self.assert_configuration_invalid(
            "DJANGO_CSRF_TRUSTED_ORIGINS",
            overrides={
                "DJANGO_CSRF_TRUSTED_ORIGINS": "example.org"
            },
        )

    def test_origin_with_path_rejected(self):
        self.assert_configuration_invalid(
            "DJANGO_CSRF_TRUSTED_ORIGINS",
            overrides={
                "DJANGO_CSRF_TRUSTED_ORIGINS": (
                    "https://example.org/login"
                )
            },
        )

    def test_origin_with_credentials_rejected(self):
        self.assert_configuration_invalid(
            "DJANGO_CSRF_TRUSTED_ORIGINS",
            overrides={
                "DJANGO_CSRF_TRUSTED_ORIGINS": (
                    "https://user:password@example.org"
                )
            },
        )

    def test_malformed_ipv6_origin_rejected(self):
        self.assert_configuration_invalid(
            "DJANGO_CSRF_TRUSTED_ORIGINS",
            overrides={
                "DJANGO_CSRF_TRUSTED_ORIGINS": "https://[::1"
            },
        )

    def test_unrestricted_origin_wildcard_rejected(self):
        self.assert_configuration_invalid(
            "DJANGO_CSRF_TRUSTED_ORIGINS",
            overrides={
                "DJANGO_CSRF_TRUSTED_ORIGINS": "https://*"
            },
        )

    def test_hosted_http_origin_rejected(self):
        self.assert_configuration_invalid(
            "DJANGO_CSRF_TRUSTED_ORIGINS",
            hosted=True,
            overrides={
                "DJANGO_CSRF_TRUSTED_ORIGINS": "http://example.org"
            },
        )

    def test_valid_subdomain_origin_accepted(self):
        values = self.read_settings(
            "CSRF_TRUSTED_ORIGINS",
            hosted=True,
            overrides={
                "DJANGO_CSRF_TRUSTED_ORIGINS": (
                    "https://*.example.org"
                )
            },
        )

        self.assertEqual(
            values["CSRF_TRUSTED_ORIGINS"],
            ["https://*.example.org"],
        )

    def test_valid_ipv6_origin_accepted(self):
        values = self.read_settings(
            "CSRF_TRUSTED_ORIGINS",
            overrides={
                "DJANGO_CSRF_TRUSTED_ORIGINS": "http://[::1]:3000"
            },
        )

        self.assertEqual(
            values["CSRF_TRUSTED_ORIGINS"],
            ["http://[::1]:3000"],
        )

    def test_empty_trusted_origins_accepted(self):
        values = self.read_settings(
            "CSRF_TRUSTED_ORIGINS",
            overrides={"DJANGO_CSRF_TRUSTED_ORIGINS": ""},
        )

        self.assertEqual(
            values["CSRF_TRUSTED_ORIGINS"],
            [],
        )

    def test_origin_with_query_rejected(self):
        self.assert_configuration_invalid(
            "DJANGO_CSRF_TRUSTED_ORIGINS",
            overrides={
                "DJANGO_CSRF_TRUSTED_ORIGINS": (
                    "https://example.org?test=1"
                )
            },
        )

    def test_origin_with_fragment_rejected(self):
        self.assert_configuration_invalid(
            "DJANGO_CSRF_TRUSTED_ORIGINS",
            overrides={
                "DJANGO_CSRF_TRUSTED_ORIGINS": (
                    "https://example.org#test"
                )
            },
        )

    def test_origin_with_invalid_port_rejected(self):
        for port in ("0", "65536", "abc"):
            with self.subTest(port=port):
                self.assert_configuration_invalid(
                    "DJANGO_CSRF_TRUSTED_ORIGINS",
                    overrides={
                        "DJANGO_CSRF_TRUSTED_ORIGINS": (
                            f"https://example.org:{port}"
                        )
                    },
                )


# ============================================================
# 6. Platform domain and frontend configuration
# ============================================================

class PlatformDomainTests(SettingsTestBase):

    def test_missing_platform_domain_rejected(self):
        self.assert_configuration_invalid(
            "DIVISHA_PLATFORM_DOMAIN",
            remove=("DIVISHA_PLATFORM_DOMAIN",),
        )

    def test_invalid_platform_domain_rejected(self):
        self.assert_configuration_invalid(
            "DIVISHA_PLATFORM_DOMAIN",
            overrides={
                "DIVISHA_PLATFORM_DOMAIN": "https://example.org"
            },
        )

    def test_non_fully_qualified_platform_domain_rejected(self):
        self.assert_configuration_invalid(
            "fully qualified hostnames",
            overrides={
                "DIVISHA_PLATFORM_DOMAIN": "example"
            },
        )

    def test_duplicate_canonical_alias_rejected(self):
        self.assert_configuration_invalid(
            "Platform aliases must not duplicate",
            overrides={
                "DIVISHA_PLATFORM_ALIASES": "example.org"
            },
        )

    def test_overlapping_development_domain_rejected(self):
        self.assert_configuration_invalid(
            "must not overlap",
            overrides={
                "DIVISHA_LOCAL_DOMAIN": "dev.example.org"
            },
        )

    def test_local_frontend_origin_is_generated(self):
        values = self.read_settings(
            "DIVISHA_FRONTEND_DEV_ORIGIN",
            overrides={
                "DIVISHA_FRONTEND_DEV_PORT": "4000",
                "DIVISHA_FRONTEND_DEV_SCHEME": "https",
            },
        )

        self.assertEqual(
            values["DIVISHA_FRONTEND_DEV_ORIGIN"],
            "https://localhost:4000",
        )

    def test_hosted_frontend_dev_origin_disabled(self):
        values = self.read_settings(
            "DIVISHA_FRONTEND_DEV_ORIGIN",
            hosted=True,
        )

        self.assertIsNone(
            values["DIVISHA_FRONTEND_DEV_ORIGIN"]
        )

    def test_invalid_frontend_port_rejected(self):
        for port in ("0", "65536", "abc"):
            with self.subTest(port=port):
                self.assert_configuration_invalid(
                    "DIVISHA_FRONTEND_DEV_PORT",
                    overrides={
                        "DIVISHA_FRONTEND_DEV_PORT": port
                    },
                )

    def test_invalid_frontend_scheme_rejected(self):
        self.assert_configuration_invalid(
            "DIVISHA_FRONTEND_DEV_SCHEME",
            overrides={
                "DIVISHA_FRONTEND_DEV_SCHEME": "ftp"
            },
        )


# ============================================================
# 7. PostgreSQL configuration
# ============================================================

class PostgreSQLConfigurationTests(SettingsTestBase):

    def test_invalid_postgresql_port_rejected(self):
        for hosted in (False, True):
            for port in ("0", "65536", "abc"):
                with self.subTest(hosted=hosted, port=port):
                    self.assert_configuration_invalid(
                        "PGPORT",
                        hosted=hosted,
                        overrides={"PGPORT": port},
                    )

    def test_missing_hosted_postgresql_variables_rejected(self):
        for name in (
            "PGDATABASE",
            "PGUSER",
            "PGPASSWORD",
            "PGHOST",
            "PGPORT",
        ):
            with self.subTest(variable=name):
                self.assert_configuration_invalid(
                    name,
                    hosted=True,
                    remove=(name,),
                )

    def test_valid_postgresql_configuration_accepted(self):
        for hosted in (False, True):
            with self.subTest(hosted=hosted):
                self.assert_configuration_valid(
                    hosted=hosted,
                    overrides={"PGPORT": "5432"},
                )


# ============================================================
# 8. SQLite configuration
# ============================================================

class SQLiteConfigurationTests(SettingsTestBase):

    def test_local_sqlite_configuration_accepted(self):
        self.assert_configuration_valid(
            overrides={"DIVISHA_SQLITE": "1"},
        )

    def test_missing_hosted_sqlite_path_rejected(self):
        self.assert_configuration_invalid(
            "DIVISHA_SQLITE_PATH",
            hosted=True,
            overrides={"DIVISHA_SQLITE": "1"},
        )

    def test_relative_hosted_sqlite_path_rejected(self):
        self.assert_configuration_invalid(
            "must be absolute",
            hosted=True,
            overrides={
                "DIVISHA_SQLITE": "1",
                "DIVISHA_SQLITE_PATH": "test.sqlite3",
            },
        )

    def test_nonexistent_hosted_sqlite_file_rejected(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "missing.sqlite3"

            self.assert_configuration_invalid(
                "database file does not exist",
                hosted=True,
                overrides={
                    "DIVISHA_SQLITE": "1",
                    "DIVISHA_SQLITE_PATH": str(path),
                },
            )

    def test_valid_hosted_sqlite_path_accepted(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "verification.sqlite3"
            path.touch()

            self.assert_configuration_valid(
                hosted=True,
                overrides={
                    "DIVISHA_SQLITE": "1",
                    "DIVISHA_SQLITE_PATH": str(path),
                },
            )



# ============================================================
# 9. Transport and browser security test infrastructure
# ============================================================

SECURITY_BEHAVIOUR_SCRIPT = """
import json
import django

django.setup()

from django.conf import settings
from django.http import HttpResponse
from django.middleware.security import SecurityMiddleware
from django.middleware.clickjacking import XFrameOptionsMiddleware
from django.middleware.csrf import CsrfViewMiddleware, get_token
from django.contrib.sessions.middleware import SessionMiddleware
from django.test import RequestFactory, override_settings


factory = RequestFactory()

hosted = not settings.DEBUG

host = "example.org" if hosted else "localhost"

results = {}


# ------------------------------------------------------------
# 9A. HTTPS and reverse proxy behaviour
# ------------------------------------------------------------

request = factory.get(
    "/",
    HTTP_HOST=host,
    HTTP_X_FORWARDED_PROTO="https",
    HTTP_X_FORWARDED_HOST="untrusted.example",
    HTTP_X_FORWARDED_PORT="443",
)

results["forwarded_https_ignored"] = (
    not request.is_secure()
)

results["forwarded_host_ignored"] = (
    request.get_host() == host
)

results["forwarded_port_ignored"] = (
    request.get_port() == "80"
)

secure_request = factory.get(
    "/",
    secure=True,
    HTTP_HOST=host,
)

results["native_https_recognized"] = (
    secure_request.is_secure()
)

security = SecurityMiddleware(
    lambda request: HttpResponse("OK")
)

response = security(request)

results["django_redirect_disabled"] = (
    response.status_code == 200
)


# ------------------------------------------------------------
# 9B. Browser security headers
# ------------------------------------------------------------

response = security(secure_request)

results["content_type_protection"] = (
    response.get("X-Content-Type-Options") == "nosniff"
)

results["referrer_policy"] = (
    response.get("Referrer-Policy") == "same-origin"
)

results["cross_origin_opener_policy"] = (
    response.get("Cross-Origin-Opener-Policy")
    == "same-origin"
)

results["hsts_deferred"] = (
    "Strict-Transport-Security" not in response
)

frame = XFrameOptionsMiddleware(
    lambda request: HttpResponse("OK")
)

response = frame(secure_request)

results["clickjacking_protection"] = (
    response.get("X-Frame-Options") == "DENY"
)


# ------------------------------------------------------------
# 9C. CSRF cookie behaviour
# ------------------------------------------------------------

csrf = CsrfViewMiddleware(
    lambda request: HttpResponse("OK")
)

csrf_request = factory.get(
    "/",
    secure=hosted,
    HTTP_HOST=host,
)

get_token(csrf_request)

response = csrf.process_response(
    csrf_request,
    HttpResponse("OK"),
)

cookie = response.cookies[
    settings.CSRF_COOKIE_NAME
]

results["csrf_secure"] = (
    bool(cookie["secure"]) == hosted
)

results["csrf_httponly_compatibility"] = (
    not bool(cookie["httponly"])
)

results["csrf_samesite"] = (
    cookie["samesite"] == "Lax"
)

results["csrf_host_only"] = (
    not cookie["domain"]
)

results["csrf_path"] = (
    cookie["path"] == "/"
)


# ------------------------------------------------------------
# 9D. Session cookie behaviour
# ------------------------------------------------------------

with override_settings(
    SESSION_ENGINE=(
        "django.contrib.sessions.backends.signed_cookies"
    )
):

    session = SessionMiddleware(
        lambda request: HttpResponse("OK")
    )

    session_request = factory.get(
        "/",
        secure=hosted,
        HTTP_HOST=host,
    )

    session.process_request(session_request)

    session_request.session["verification"] = True

    response = session.process_response(
        session_request,
        HttpResponse("OK"),
    )

    cookie = response.cookies[
        settings.SESSION_COOKIE_NAME
    ]

    results["session_secure"] = (
        bool(cookie["secure"]) == hosted
    )

    results["session_httponly"] = (
        bool(cookie["httponly"])
    )

    results["session_samesite"] = (
        cookie["samesite"] == "Lax"
    )

    results["session_host_only"] = (
        not cookie["domain"]
    )

    results["session_path"] = (
        cookie["path"] == "/"
    )


print(json.dumps(results))
"""


# ============================================================
# 10. Permanent transport and browser security tests
# ============================================================

class TransportSecurityTests(SettingsTestBase):

    def assert_security_behaviour(self, *, hosted):
        """Verify actual middleware behaviour in isolation."""

        result = self.assert_configuration_valid(
            hosted=hosted,
            code=SECURITY_BEHAVIOUR_SCRIPT,
        )

        results = json.loads(result.stdout)

        expected_checks = {
            "forwarded_https_ignored",
            "forwarded_host_ignored",
            "forwarded_port_ignored",
            "native_https_recognized",
            "django_redirect_disabled",

            "content_type_protection",
            "referrer_policy",
            "cross_origin_opener_policy",
            "hsts_deferred",
            "clickjacking_protection",

            "csrf_secure",
            "csrf_httponly_compatibility",
            "csrf_samesite",
            "csrf_host_only",
            "csrf_path",

            "session_secure",
            "session_httponly",
            "session_samesite",
            "session_host_only",
            "session_path",
        }

        self.assertEqual(
            set(results),
            expected_checks,
            "Security behaviour checks are missing or unexpected.",
        )

        for name in sorted(expected_checks):
            with self.subTest(
                hosted=hosted,
                security_check=name,
            ):
                self.assertIs(
                    results[name],
                    True,
                    f"Security behaviour failed: {name}",
                )

    def test_local_security_behaviour(self):
        self.assert_security_behaviour(
            hosted=False,
        )

    def test_hosted_security_behaviour(self):
        self.assert_security_behaviour(
            hosted=True,
        )

    def test_reverse_proxy_trust_disabled(self):
        for hosted in (False, True):
            with self.subTest(hosted=hosted):

                values = self.read_settings(
                    "SECURE_PROXY_SSL_HEADER",
                    "USE_X_FORWARDED_HOST",
                    "USE_X_FORWARDED_PORT",
                    hosted=hosted,
                )

                self.assertIsNone(
                    values["SECURE_PROXY_SSL_HEADER"]
                )

                self.assertIs(
                    values["USE_X_FORWARDED_HOST"],
                    False,
                )

                self.assertIs(
                    values["USE_X_FORWARDED_PORT"],
                    False,
                )

    def test_https_redirect_managed_by_hosting_edge(self):
        values = self.read_settings(
            "SECURE_SSL_REDIRECT",
            hosted=True,
        )

        self.assertIs(
            values["SECURE_SSL_REDIRECT"],
            False,
        )

    def test_hsts_remains_deferred(self):
        values = self.read_settings(
            "SECURE_HSTS_SECONDS",
            "SECURE_HSTS_INCLUDE_SUBDOMAINS",
            "SECURE_HSTS_PRELOAD",
            hosted=True,
        )

        self.assertEqual(
            values["SECURE_HSTS_SECONDS"],
            0,
        )

        self.assertIs(
            values["SECURE_HSTS_INCLUDE_SUBDOMAINS"],
            False,
        )

        self.assertIs(
            values["SECURE_HSTS_PRELOAD"],
            False,
        )

    def test_hosted_session_and_csrf_cookies_are_secure(self):
        values = self.read_settings(
            "SESSION_COOKIE_SECURE",
            "CSRF_COOKIE_SECURE",
            hosted=True,
        )

        self.assertIs(
            values["SESSION_COOKIE_SECURE"],
            True,
        )

        self.assertIs(
            values["CSRF_COOKIE_SECURE"],
            True,
        )

    def test_local_http_cookie_compatibility(self):
        values = self.read_settings(
            "SESSION_COOKIE_SECURE",
            "CSRF_COOKIE_SECURE",
        )

        self.assertIs(
            values["SESSION_COOKIE_SECURE"],
            False,
        )

        self.assertIs(
            values["CSRF_COOKIE_SECURE"],
            False,
        )

    def test_required_security_middleware_enabled(self):
        values = self.read_settings(
            "MIDDLEWARE",
            hosted=True,
        )

        middleware = values["MIDDLEWARE"]

        required_middleware = (
            "django.middleware.security.SecurityMiddleware",
            "django.contrib.sessions.middleware.SessionMiddleware",
            "django.middleware.csrf.CsrfViewMiddleware",
            "django.contrib.auth.middleware.AuthenticationMiddleware",
            "django.middleware.clickjacking.XFrameOptionsMiddleware",
        )

        for name in required_middleware:
            with self.subTest(middleware=name):
                self.assertIn(name, middleware)

        self.assertEqual(
            middleware[0],
            "django.middleware.security.SecurityMiddleware",
        )

        self.assertLess(
            middleware.index(
                "django.contrib.sessions.middleware.SessionMiddleware"
            ),
            middleware.index(
                "django.contrib.auth.middleware.AuthenticationMiddleware"
            ),
        )
