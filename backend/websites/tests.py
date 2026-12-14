from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import Client, SimpleTestCase, TestCase, override_settings
from django.utils import timezone

from kernel.models import AuditEvent
from tenancy.models import BusinessType, Domain, Tenant

from .api import normalize_hostname, parse_request_hostname
from .models import LandingPage, Website

class StageTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_stage", verbosity=0)
        cls.users = get_user_model().objects

    def sign_in(self, username):
        self.client.force_login(self.users.get(username=username))

    def page(self, slug):
        return self.client.get("/api/page/", {"host": f"{slug}.localhost:3000"})

    def test_seed_is_repeatable_and_public_routes_are_isolated(self):
        call_command("seed_stage", verbosity=0)
        self.assertEqual(BusinessType.objects.count(), 2)
        self.assertEqual(Tenant.objects.count(), 4)
        self.assertEqual(self.users.count(), 5)
        for slug, title in [
            ("jeetu-restau", "Jeetu Da Dhaba"), ("teal-restau", "Teal Restaurant"),
            ("apexacademy-edu", "Apex Academy"), ("horizon-edu", "Horizon Academy"),
        ]:
            self.assertEqual(self.page(slug).json()["title"], title)
        self.assertEqual(self.page("unknown").status_code, 404)
        Tenant.objects.filter(slug="jeetu-restau").update(active=False)
        self.assertEqual(self.page("jeetu-restau").status_code, 404)

    def test_cross_tenant_read_and_write_are_denied(self):
        self.sign_in("jeetu_restau_admin")
        self.assertContains(self.client.get("/panel/"), "Jeetu Da Dhaba")
        self.assertNotContains(self.client.get("/panel/"), "Teal Restaurant")
        url = "/panel/t/teal-restau/"
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.post(url, {"action": "publish"}).status_code, 404)
        self.assertEqual(self.client.post(url, {
            "action": "save", "draft_title": "Changed", "draft_description": "Changed",
        }).status_code, 404)
        self.assertFalse(AuditEvent.objects.exists())

    def test_editor_saves_draft_but_cannot_publish(self):
        self.sign_in("teal_restau_admin")
        url = "/panel/t/teal-restau/"
        self.assertEqual(self.client.post(url, {
            "action": "save", "draft_title": "New Draft", "draft_description": "New text",
        }).status_code, 302)
        self.assertEqual(Website.objects.get(tenant__slug="teal-restau").draft_title, "New Draft")
        self.assertEqual(self.page("teal-restau").json()["title"], "Teal Restaurant")
        self.assertEqual(self.client.post(url, {"action": "publish"}).status_code, 403)

    def test_reviewer_can_publish_but_cannot_edit(self):
        self.sign_in("horizon_edu_admin")
        url = "/panel/t/horizon-edu/"
        self.assertEqual(self.client.post(url, {
            "action": "save", "draft_title": "Changed", "draft_description": "Changed",
        }).status_code, 403)
        self.assertEqual(self.client.post(url, {"action": "publish"}).status_code, 302)
        self.assertEqual(AuditEvent.objects.get().action, "website.publish")

    def test_owner_publishes_and_request_id_matches_audit(self):
        self.sign_in("jeetu_restau_admin")
        url = "/panel/t/jeetu-restau/"
        self.assertEqual(self.client.post(url, {
            "action": "save", "draft_title": "New title", "draft_description": "New text",
        }).status_code, 302)
        response = self.client.post(url, {"action": "publish"})
        self.assertEqual(str(AuditEvent.objects.get(action="website.publish").request_id),
                         response.headers["X-Request-ID"])
        self.assertEqual(self.page("jeetu-restau").json()["title"], "New title")

    def test_offerings_and_contact_keep_the_previous_snapshot_until_publish(self):
        self.sign_in("jeetu_restau_admin")
        panel = "/panel/t/jeetu-restau/"
        draft = {
            "action": "save",
            "draft_title": "Jeetu Da Dhaba",
            "draft_description": "Local restaurant",
            "draft_offerings": "Paneer Tikka | ₹240",
            "draft_hours": "Mon–Sat, 12–9 pm",
            "draft_contact": "Contact the restaurant for reservations",
        }
        self.assertEqual(self.client.post(panel, draft).status_code, 302)
        self.assertEqual(self.page("jeetu-restau").json()["offerings"], [])
        self.assertEqual(self.client.post(panel, {"action": "publish"}).status_code, 302)
        page = self.page("jeetu-restau").json()
        self.assertEqual(page["offerings"], [{"name": "Paneer Tikka", "detail": "₹240",  "image_url": "" }])
        self.assertEqual(page["hours"], draft["draft_hours"])
        self.assertEqual(page["contact"], draft["draft_contact"])
        self.assertEqual(self.page("teal-restau").json()["offerings"], [])

        draft["draft_offerings"] = "Paneer Tikka | ₹260"
        self.assertEqual(self.client.post(panel, draft).status_code, 302)
        self.assertEqual(self.page("jeetu-restau").json()["offerings"], page["offerings"])
        self.assertEqual(self.client.post(panel, {"action": "publish"}).status_code, 302)
        self.assertEqual(self.page("jeetu-restau").json()["offerings"][0]["detail"], "₹260")

    def test_navigation_preview_save_and_publish_stay_tenant_scoped(self):
        self.sign_in("jeetu_restau_admin")
        panel = "/panel/t/jeetu-restau/"
        template = self.page("jeetu-restau").json()["template"]
        draft = {
            "draft_title": "Jeetu Da Dhaba",
            "draft_description": "About the restaurant",
            "draft_offerings": "Paneer Tikka | ₹240",
            "draft_menu_style": "brand-store",
            "draft_logo_url": "https://example.com/logo.png",
            "draft_announcement": "Weekend special",
            "draft_hero_image_url": "https://example.com/hero.jpg",
            "draft_whatsapp_number": "919876543210",
        }
        preview = self.client.post(panel, {**draft, "action": "preview"})
        self.assertContains(preview, "Draft menu preview")
        self.assertContains(preview, "Weekend special")
        self.assertFalse(AuditEvent.objects.exists())
        self.assertEqual(Website.objects.get(tenant__slug="jeetu-restau").draft_menu_style, "")
        self.assertEqual(self.client.post(panel, {**draft, "action": "save"}).status_code, 302)
        unpublished = self.page("jeetu-restau").json()
        self.assertIsNone(unpublished["navigation"])
        self.assertIsNone(unpublished["hero_image_url"])
        self.assertIsNone(unpublished["whatsapp_url"])
        self.assertEqual(self.client.post(panel, {"action": "publish"}).status_code, 302)
        page = self.page("jeetu-restau").json()
        self.assertEqual(page["template"], template)
        self.assertEqual(page["site_name"], Website.objects.get(tenant__slug="jeetu-restau").tenant.name)
        self.assertEqual(page["hero_image_url"], draft["draft_hero_image_url"])
        self.assertEqual(page["whatsapp_url"], "https://wa.me/919876543210")
        self.assertEqual(page["navigation"], {
            "style": "brand-store",
            "logo_url": draft["draft_logo_url"],
            "announcement": draft["draft_announcement"],
            "links": [
                {"label": "Home", "href": "#home"},
                {"label": "Menu", "href": "#offerings"},
                {"label": "About", "href": "#about"},
            ],
            "mobile_bottom_bar": False,
        })
        other_tenant = self.page("teal-restau").json()
        self.assertIsNone(other_tenant["navigation"])
        self.assertIsNone(other_tenant["hero_image_url"])
        self.assertIsNone(other_tenant["whatsapp_url"])

    def test_storefront_rejects_invalid_whatsapp_number(self):
        self.sign_in("jeetu_restau_admin")
        response = self.client.post("/panel/t/jeetu-restau/", {
            "action": "save",
            "draft_title": "Jeetu Da Dhaba",
            "draft_description": "Restaurant",
            "draft_whatsapp_number": "+91-9876543210",
        })
        self.assertContains(response, "Enter the country code and number using digits only.")
        self.assertFalse(AuditEvent.objects.exists())

    def test_navigation_rejects_an_incompatible_preset(self):
        self.sign_in("apexacademy_edu_admin")
        response = self.client.post("/panel/t/apexacademy-edu/", {
            "action": "save",
            "draft_title": "Apex Academy",
            "draft_description": "School",
            "draft_menu_style": "quick-order",
        })
        self.assertContains(response, "Select a valid choice")
        self.assertFalse(AuditEvent.objects.exists())

    def test_panel_requires_login_and_csrf(self):
        url = "/panel/t/jeetu-restau/"
        self.assertRedirects(self.client.get(url), f"/panel/login/?next={url}")
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.users.get(username="jeetu_restau_admin"))
        self.assertEqual(client.post(url, {"action": "publish"}).status_code, 403)

    def test_platform_admin_is_separate(self):
        self.sign_in("jeetu_restau_admin")
        self.assertEqual(self.client.get("/platform-admin/").status_code, 302)
        operator = self.users.create_superuser(username="platform_admin", password=None)
        self.client.force_login(operator)
        self.assertContains(self.client.get("/platform-admin/"), "Divisha Platform Admin")
        self.assertEqual(self.client.get("/panel/t/jeetu-restau/").status_code, 404)

    def test_platform_support_can_view_but_cannot_write_or_manage_users(self):
        self.sign_in("platform_support")
        base = "/platform-admin/tenancy/tenant/"
        tenant = Tenant.objects.get(slug="jeetu-restau")
        self.assertContains(self.client.get(base), "Jeetu Da Dhaba")
        self.assertEqual(self.client.post(f"{base}{tenant.pk}/change/", {}).status_code, 403)
        self.assertEqual(self.client.get(f"{base}add/").status_code, 403)
        self.assertEqual(self.client.get("/platform-admin/auth/user/").status_code, 403)


class TemplatePilotTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_landings", verbosity=0)
        call_command("seed_template_pilot", verbosity=0)

    def test_seed_is_repeatable_and_offers_five_choices_per_type(self):
        from .management.commands.seed_template_pilot import PILOT
        from .registry import template_choices

        call_command("seed_template_pilot", verbosity=0)
        self.assertEqual(Tenant.objects.count(), 9)
        self.assertEqual(get_user_model().objects.count(), 9)
        for business_type, _, sites in PILOT:
            self.assertEqual(len(template_choices(business_type)), 5)
            landing = self.client.get("/api/page/", {"host": f"{business_type}.localhost:3000"})
            self.assertEqual(landing.json()["page_type"], "business_landing")
            keys = set()
            for slug, _, key, _ in sites:
                page = self.client.get("/api/page/", {"host": f"{slug}.localhost:3000"})
                self.assertEqual(page.status_code, 200)
                self.assertEqual(page.json()["template"], key)
                self.assertIn("layout", page.json()["presentation"])
                keys.add(key)
            self.assertEqual(len(keys), 3)

    def test_template_selection_is_scoped_and_requires_publish(self):
        slug = "pilot-tandoor-restau"
        user = get_user_model().objects.get(username="pilot_tandoor_restau_admin")
        self.client.force_login(user)
        panel = f"/panel/t/{slug}/"
        hostname = {"host": f"{slug}.localhost:3000"}
        draft = {"action": "save", "draft_title": "Tandoor House", "draft_description": "New menu"}
        wrong_type = self.client.post(panel, {**draft, "template": "tour-adventure"})
        self.assertContains(wrong_type, "Select a valid choice")
        self.assertEqual(self.client.get("/api/page/", hostname).json()["template"], "restaurant-classic")
        self.assertEqual(
            self.client.post(panel, {**draft, "template": "restaurant-night"}).status_code, 302,
        )
        self.assertEqual(self.client.get("/api/page/", hostname).json()["template"], "restaurant-classic")
        self.assertEqual(self.client.post(panel, {"action": "publish"}).status_code, 302)
        self.assertEqual(self.client.get("/api/page/", hostname).json()["template"], "restaurant-night")
        self.assertEqual(self.client.get("/panel/t/pilot-wild-tour/").status_code, 404)

    def test_programmes_and_timcy_packages_publish_independently(self):
        from tenancy.models import Domain

        timcy = Tenant.objects.get(slug="pilot-wild-tour")
        Domain.objects.create(tenant=timcy, hostname="timcy-tour.divisha.org")
        for slug, host, entry, variant in (
            ("pilot-river-edu", "pilot-river-edu.localhost", "Admissions | Opens 1 August", "education-admissions"),
            ("pilot-wild-tour", "timcy-tour.divisha.org", "Weekend trek | 2 days", "tour-adventure"),
        ):
            with self.subTest(slug=slug):
                self.client.force_login(get_user_model().objects.get(username=slug.replace("-", "_") + "_admin"))
                panel = f"/panel/t/{slug}/"
                query = {"host": host}
                self.assertEqual(self.client.post(panel, {
                    "action": "save",
                    "draft_title": "Updated site",
                    "draft_description": "Updated description",
                    "draft_offerings": entry,
                }).status_code, 302)
                self.assertEqual(self.client.get("/api/page/", query).json()["offerings"], [])
                self.assertEqual(self.client.post(panel, {"action": "publish"}).status_code, 302)
                name, detail = entry.split(" | ")
                page = self.client.get("/api/page/", query).json()
                self.assertEqual(page["offerings"], [{"name": name, "detail": detail,  "image_url": ""}])

                self.assertEqual(page["template"], variant)

        landing = self.client.get("/api/page/", {"host": "tour.divisha.org"}).json()
        self.assertEqual(landing["page_type"], "business_landing")


@override_settings(
    DIVISHA_LOCAL=True,
    DIVISHA_PLATFORM_DOMAIN="example.org",
    DIVISHA_PLATFORM_ALIASES=("www.example.org",),
    DIVISHA_LOCAL_DOMAIN="localhost",
    DIVISHA_FRONTEND_DEV_PORT=3000,
    DIVISHA_FRONTEND_DEV_SCHEME="http",
    DIVISHA_FRONTEND_DEV_ORIGIN="http://localhost:3000",
)
class HostnameResolutionTests(SimpleTestCase):

    def test_hostname_normalization(self):
        cases = (
            ("example.org", "example.org"),
            ("EXAMPLE.ORG", "example.org"),
            ("example.org.", "example.org"),
            ("RESTAU.EXAMPLE.ORG.", "restau.example.org"),
            ("localhost", "localhost"),
            ("RESTAU.LOCALHOST.", "restau.localhost"),
        )

        for value, expected in cases:
            with self.subTest(value=value):
                self.assertEqual(
                    normalize_hostname(value),
                    expected,
                )

    def test_malformed_hostnames_are_rejected(self):
        cases = (
            "",
            " example.org",
            "example.org ",
            "https://example.org",
            "example.org/path",
            "example.org?test=1",
            "example.org#section",
            "user@example.org",
            "example..org",
            "-example.org",
            "example-.org",
            "example_org",
            "example.org:",
            "example.org:abc",
            "example.org:0",
            "example.org:65536",
            "example.org:-443",
            "example.org:443:443",
            "127.0.0.1",
            "[::1]",
            "12345",
            "example.org:80",
            "example.org:3000",
            "example.org..",
            "éxample.org",
            "a" * 64 + ".org",
        )

        for host in cases:
            with self.subTest(host=host):
                self.assertIsNone(
                    parse_request_hostname(host)
                )

    def test_valid_production_hostnames(self):
        cases = (
            ("example.org", "example.org"),
            ("EXAMPLE.ORG", "example.org"),
            ("example.org.", "example.org"),
            ("example.org:443", "example.org"),
            ("restau.example.org", "restau.example.org"),
            ("tenant.example.net", "tenant.example.net"),
        )

        for host, expected in cases:
            with self.subTest(host=host):
                self.assertEqual(
                    parse_request_hostname(host),
                    expected,
                )

    @override_settings(
        DIVISHA_FRONTEND_DEV_PORT=4000,
        DIVISHA_FRONTEND_DEV_ORIGIN="http://localhost:4000",
    )
    def test_configurable_development_port(self):
        cases = (
            ("localhost:4000", "localhost"),
            ("restau.localhost:4000", "restau.localhost"),
            ("localhost:3000", None),
            ("restau.localhost:3000", None),
            ("localhost", "localhost"),
            ("LOCALHOST:4000", "localhost"),
            ("localhost.:4000", "localhost"),
        )

        for host, expected in cases:
            with self.subTest(host=host):
                self.assertEqual(
                    parse_request_hostname(host),
                    expected,
                )

    @override_settings(
        DIVISHA_LOCAL_DOMAIN="dev.example.test",
        DIVISHA_FRONTEND_DEV_PORT=8443,
        DIVISHA_FRONTEND_DEV_SCHEME="https",
        DIVISHA_FRONTEND_DEV_ORIGIN="https://dev.example.test:8443",
    )
    def test_custom_development_domain(self):
        cases = (
            ("dev.example.test:8443", "dev.example.test"),
            (
                "restau.dev.example.test:8443",
                "restau.dev.example.test",
            ),
            ("dev.example.test:3000", None),
            ("localhost:8443", None),
            ("restau.localhost:8443", None),
            ("example.org:443", "example.org"),
        )

        for host, expected in cases:
            with self.subTest(host=host):
                self.assertEqual(
                    parse_request_hostname(host),
                    expected,
                )

    @override_settings(
        DIVISHA_LOCAL=False,
        DIVISHA_FRONTEND_DEV_PORT=None,
        DIVISHA_FRONTEND_DEV_SCHEME=None,
        DIVISHA_FRONTEND_DEV_ORIGIN=None,
    )
    def test_production_rejects_development_hostnames(self):
        for local_domain in ("localhost", "dev.example.test"):
            with override_settings(
                DIVISHA_LOCAL_DOMAIN=local_domain,
            ):
                cases = (
                    "localhost",
                    "localhost:3000",
                    "restau.localhost",
                    "restau.localhost:3000",
                    local_domain,
                    f"{local_domain}:4000",
                    f"restau.{local_domain}",
                    f"restau.{local_domain}:4000",
                )

                for host in cases:
                    with self.subTest(
                        local_domain=local_domain,
                        host=host,
                    ):
                        self.assertIsNone(
                            parse_request_hostname(host)
                        )

                self.assertEqual(
                    parse_request_hostname("example.org"),
                    "example.org",
                )

                self.assertEqual(
                    parse_request_hostname("example.org:443"),
                    "example.org",
                )

                self.assertIsNone(
                    parse_request_hostname("example.org:3000")
                )

@override_settings(
    ALLOWED_HOSTS=["testserver"],
    DIVISHA_LOCAL=True,
    DIVISHA_PLATFORM_DOMAIN="example.org",
    DIVISHA_PLATFORM_ALIASES=("www.example.org",),
    DIVISHA_LOCAL_DOMAIN="localhost",
    DIVISHA_FRONTEND_DEV_PORT=4000,
    DIVISHA_FRONTEND_DEV_SCHEME="http",
    DIVISHA_FRONTEND_DEV_ORIGIN="http://localhost:4000",
)
class DomainResolutionIntegrationTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        published_at = timezone.now()

        cls.restaurant = BusinessType.objects.create(
            slug="restau",
            name="Restaurant",
        )

        cls.education = BusinessType.objects.create(
            slug="edu",
            name="Education",
        )

        cls.tour = BusinessType.objects.create(
            slug="tour",
            name="Tour",
        )

        # Published landing pages.

        for hostname, business_type, title in (
            ("example.org", None, "Test Platform"),
            (
                "restau.example.org",
                cls.restaurant,
                "Restaurant Landing",
            ),
            (
                "edu.example.org",
                cls.education,
                "Education Landing",
            ),
            (
                "tour.example.net",
                cls.tour,
                "Tour Landing",
            ),
        ):
            LandingPage.objects.create(
                hostname=hostname,
                business_type=business_type,
                draft_title=title,
                draft_description="Draft landing description",
                published_title=title,
                published_description="Published landing description",
                published_at=published_at,
            )

        # Tenant records and their exact domain mappings.

        for slug, name, active, published, has_website in (
            ("alpha", "Alpha Restaurant", True, True, True),
            ("beta", "Beta Restaurant", True, True, True),
            ("inactive", "Inactive Restaurant", False, True, True),
            ("unpublished", "Unpublished Restaurant", True, False, True),
            ("missing", "Missing Website", True, False, False),
        ):
            tenant = Tenant.objects.create(
                business_type=cls.restaurant,
                slug=slug,
                name=name,
                active=active,
            )

            Domain.objects.create(
                tenant=tenant,
                hostname=f"{slug}.example.org",
            )

            if not has_website:
                continue

            Website.objects.create(
                tenant=tenant,
                template="restaurant-classic",
                draft_title=f"{name} Draft",
                draft_description="Private draft description",
                published_template=(
                    "restaurant-classic" if published else ""
                ),
                published_title=name if published else "",
                published_description=(
                    "Public website description" if published else ""
                ),
                published_at=published_at if published else None,
            )

    def page(self, host):
        return self.client.get(
            "/api/page/",
            {"host": host},
        )

    def test_database_fixtures_are_complete(self):
        self.assertEqual(BusinessType.objects.count(), 3)
        self.assertEqual(LandingPage.objects.count(), 4)
        self.assertEqual(Tenant.objects.count(), 5)
        self.assertEqual(Domain.objects.count(), 5)
        self.assertEqual(Website.objects.count(), 4)

        self.assertEqual(
            Tenant.objects.filter(active=True).count(),
            4,
        )

        self.assertEqual(
            Website.objects.filter(
                published_at__isnull=False,
            ).count(),
            3,
        )

        self.assertFalse(
            Website.objects.filter(
                tenant__slug="missing",
            ).exists()
        )

        self.assertIsNone(
            Website.objects.get(
                tenant__slug="unpublished",
            ).published_at
        )

    def test_custom_platform_domain_resolves(self):
        for host in (
            "example.org",
            "EXAMPLE.ORG",
            "example.org.",
            "example.org:443",
        ):
            with self.subTest(host=host):
                response = self.page(host)

                self.assertEqual(response.status_code, 200)

                data = response.json()

                self.assertEqual(
                    data["page_type"],
                    "platform_landing",
                )
                self.assertEqual(
                    data["title"],
                    "Test Platform",
                )

    def test_platform_alias_resolves_canonical_landing(self):
        canonical = self.page("example.org")

        self.assertEqual(canonical.status_code, 200)

        for host in (
            "www.example.org",
            "WWW.EXAMPLE.ORG",
            "www.example.org.",
            "www.example.org:443",
        ):
            with self.subTest(host=host):
                response = self.page(host)

                self.assertEqual(response.status_code, 200)
                self.assertEqual(
                    response.json(),
                    canonical.json(),
                )

    def test_business_landing_domains_resolve(self):
        cases = (
            ("restau.example.org", "Restaurant Landing"),
            ("edu.example.org", "Education Landing"),
            ("tour.example.net", "Tour Landing"),
        )

        for host, title in cases:
            with self.subTest(host=host):
                response = self.page(host)

                self.assertEqual(response.status_code, 200)

                data = response.json()

                self.assertEqual(
                    data["page_type"],
                    "business_landing",
                )
                self.assertEqual(data["title"], title)

    def test_local_development_landing_resolution(self):
        cases = (
            ("localhost:4000", "Test Platform"),
            ("localhost", "Test Platform"),
            ("restau.localhost:4000", "Restaurant Landing"),
            ("edu.localhost:4000", "Education Landing"),
        )

        for host, title in cases:
            with self.subTest(host=host):
                response = self.page(host)

                self.assertEqual(response.status_code, 200)
                self.assertEqual(
                    response.json()["title"],
                    title,
                )

        for host in (
            "localhost:3000",
            "restau.localhost:3000",
            "unknown.localhost:4000",
        ):
            with self.subTest(host=host):
                response = self.page(host)

                self.assertEqual(response.status_code, 404)
                self.assertEqual(
                    response.json(),
                    {"detail": "Website not found."},
                )

    def test_landing_links_follow_environment_configuration(self):
        cases = (
            (
                "example.org",
                [
                    {
                        "label": "Education",
                        "href": "https://edu.example.org/",
                    },
                    {
                        "label": "Restaurant",
                        "href": "https://restau.example.org/",
                    },
                    {
                        "label": "Tour",
                        "href": "https://tour.example.net/",
                    },
                ],
            ),
            (
                "localhost:4000",
                [
                    {
                        "label": "Education",
                        "href": "http://edu.localhost:4000/",
                    },
                    {
                        "label": "Restaurant",
                        "href": "http://restau.localhost:4000/",
                    },
                    {
                        "label": "Tour",
                        "href": "https://tour.example.net/",
                    },
                ],
            ),
        )

        for host, expected_links in cases:
            with self.subTest(host=host):
                response = self.page(host)

                self.assertEqual(response.status_code, 200)
                self.assertEqual(
                    response.json()["links"],
                    expected_links,
                )

    @override_settings(
        DIVISHA_LOCAL_DOMAIN="dev.example.test",
        DIVISHA_FRONTEND_DEV_PORT=8443,
        DIVISHA_FRONTEND_DEV_SCHEME="https",
        DIVISHA_FRONTEND_DEV_ORIGIN=(
            "https://dev.example.test:8443"
        ),
    )
    def test_custom_development_scheme_and_domain(self):
        response = self.page("dev.example.test:8443")

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            response.json()["links"],
            [
                {
                    "label": "Education",
                    "href": (
                        "https://edu.dev.example.test:8443/"
                    ),
                },
                {
                    "label": "Restaurant",
                    "href": (
                        "https://restau.dev.example.test:8443/"
                    ),
                },
                {
                    "label": "Tour",
                    "href": "https://tour.example.net/",
                },
            ],
        )

        business = self.page(
            "restau.dev.example.test:8443"
        )

        self.assertEqual(business.status_code, 200)
        self.assertEqual(
            business.json()["title"],
            "Restaurant Landing",
        )

        self.assertEqual(
            self.page("localhost:4000").status_code,
            404,
        )

    @override_settings(
        DIVISHA_LOCAL=False,
        DIVISHA_FRONTEND_DEV_PORT=None,
        DIVISHA_FRONTEND_DEV_SCHEME=None,
        DIVISHA_FRONTEND_DEV_ORIGIN=None,
    )
    def test_production_environment_rejects_local_domains(self):
        for host in (
            "localhost",
            "localhost:4000",
            "restau.localhost",
            "restau.localhost:4000",
            "edu.localhost",
            "edu.localhost:4000",
        ):
            with self.subTest(host=host):
                response = self.page(host)

                self.assertEqual(response.status_code, 404)
                self.assertEqual(
                    response.json(),
                    {"detail": "Website not found."},
                )

        for host in (
            "example.org",
            "www.example.org",
            "restau.example.org",
            "edu.example.org",
            "tour.example.net",
        ):
            with self.subTest(host=host):
                self.assertEqual(
                    self.page(host).status_code,
                    200,
                )
    def test_active_published_tenant_resolves(self):
        response = self.page("alpha.example.org")

        self.assertEqual(response.status_code, 200)

        data = response.json()

        self.assertEqual(
            data["title"],
            "Alpha Restaurant",
        )
        self.assertEqual(
            data["description"],
            "Public website description",
        )
        self.assertEqual(
            data["business_type"],
            "restau",
        )
        self.assertEqual(
            data["template"],
            "restaurant-classic",
        )

        self.assertNotContains(
            response,
            "Private draft description",
        )
        self.assertNotContains(
            response,
            "Alpha Restaurant Draft",
        )

    def test_public_tenant_content_is_isolated(self):
        cases = (
            (
                "alpha.example.org",
                "Alpha Restaurant",
                "Beta Restaurant",
            ),
            (
                "beta.example.org",
                "Beta Restaurant",
                "Alpha Restaurant",
            ),
        )

        for host, expected_title, other_title in cases:
            with self.subTest(host=host):
                response = self.page(host)

                self.assertEqual(response.status_code, 200)
                self.assertEqual(
                    response.json()["title"],
                    expected_title,
                )
                self.assertNotContains(
                    response,
                    other_title,
                )
                self.assertNotContains(
                    response,
                    "Private draft description",
                )

    def test_inactive_tenant_is_rejected(self):
        response = self.page("inactive.example.org")

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.json(),
            {"detail": "Website not found."},
        )

    def test_unpublished_website_is_rejected(self):
        response = self.page("unpublished.example.org")

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.json(),
            {"detail": "Website not found."},
        )

    def test_tenant_without_website_is_rejected(self):
        response = self.page("missing.example.org")

        self.assertEqual(response.status_code, 404)
        self.assertEqual(
            response.json(),
            {"detail": "Website not found."},
        )

    def test_unknown_domain_is_rejected(self):
        for host in (
            "unknown.example.org",
            "unknown.example.net",
            "unknown.localhost:4000",
            "alpha.localhost:4000",
        ):
            with self.subTest(host=host):
                response = self.page(host)

                self.assertEqual(response.status_code, 404)
                self.assertEqual(
                    response.json(),
                    {"detail": "Website not found."},
                )

    def test_published_tenant_takes_precedence_over_landing(self):
        LandingPage.objects.create(
            hostname="alpha.example.org",
            draft_title="Collision Landing",
            draft_description="Draft collision content",
            published_title="Collision Landing",
            published_description="Published collision content",
            published_at=timezone.now(),
        )

        response = self.page("alpha.example.org")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["title"],
            "Alpha Restaurant",
        )
        self.assertNotContains(
            response,
            "Collision Landing",
        )

    def test_unavailable_tenant_never_falls_back_to_landing(self):
        for slug in (
            "inactive",
            "unpublished",
            "missing",
        ):
            hostname = f"{slug}.example.org"

            LandingPage.objects.create(
                hostname=hostname,
                draft_title="Fallback Landing",
                draft_description="Draft fallback content",
                published_title="Fallback Landing",
                published_description="Published fallback content",
                published_at=timezone.now(),
            )

            with self.subTest(hostname=hostname):
                response = self.page(hostname)

                self.assertEqual(response.status_code, 404)
                self.assertEqual(
                    response.json(),
                    {"detail": "Website not found."},
                )

    def test_domain_lookup_is_case_insensitive(self):
        Domain.objects.filter(
            tenant__slug="alpha",
        ).update(
            hostname="ALPHA.Example.ORG",
        )

        for host in (
            "alpha.example.org",
            "ALPHA.EXAMPLE.ORG",
            "Alpha.Example.Org.",
            "alpha.example.org:443",
        ):
            with self.subTest(host=host):
                response = self.page(host)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(
                    response.json()["title"],
                    "Alpha Restaurant",
                )


    def test_platform_landing_response_contract(self):
        response = self.page("example.org")

        self.assertEqual(response.status_code, 200)

        data = response.json()

        required_fields = {
            "page_type",
            "title",
            "description",
            "pricing",
            "links",
        }

        self.assertTrue(
            required_fields.issubset(data),
        )

        self.assertEqual(
            data["page_type"],
            "platform_landing",
        )
        self.assertIsInstance(data["title"], str)
        self.assertIsInstance(data["description"], str)
        self.assertIsInstance(data["pricing"], str)
        self.assertIsInstance(data["links"], list)

        self.assertEqual(len(data["links"]), 3)

        for link in data["links"]:
            self.assertTrue(
                {"label", "href"}.issubset(link),
            )
            self.assertIsInstance(link["label"], str)
            self.assertIsInstance(link["href"], str)

    def test_business_landing_response_contract(self):
        for host in (
            "restau.example.org",
            "edu.example.org",
            "tour.example.net",
        ):
            with self.subTest(host=host):
                response = self.page(host)

                self.assertEqual(response.status_code, 200)

                data = response.json()

                self.assertTrue(
                    {
                        "page_type",
                        "title",
                        "description",
                        "pricing",
                        "links",
                    }.issubset(data),
                )

                self.assertEqual(
                    data["page_type"],
                    "business_landing",
                )

                self.assertIsInstance(data["title"], str)
                self.assertIsInstance(
                    data["description"],
                    str,
                )
                self.assertIsInstance(data["pricing"], str)
                self.assertEqual(data["links"], [])

    def test_tenant_website_response_contract(self):
        response = self.page("alpha.example.org")

        self.assertEqual(response.status_code, 200)

        data = response.json()

        required_fields = {
            "design",
            "story_image_url",
            "title",
            "site_name",
            "description",
            "template",
            "business_type",
            "presentation",
            "offerings",
            "hours",
            "contact",
            "favicon_url",
            "hero_image_url",
            "whatsapp_url",
            "navigation",
        }

        self.assertTrue(
            required_fields.issubset(data),
            f"Missing fields: {required_fields - set(data)}",
        )

        for field in (
            "title",
            "site_name",
            "description",
            "template",
            "business_type",
            "hours",
            "contact",
        ):
            with self.subTest(field=field):
                self.assertIsInstance(data[field], str)

        self.assertIsInstance(data["offerings"], list)

        presentation = data["presentation"]

        self.assertIsInstance(presentation, dict)

        self.assertTrue(
            {"layout", "palette"}.issubset(presentation),
        )

        self.assertIsInstance(presentation["layout"], str)
        self.assertIsInstance(presentation["palette"], str)

    def test_published_offerings_response_contract(self):
        Website.objects.filter(
            tenant__slug="alpha",
        ).update(
            published_offerings="Paneer Tikka | ₹240",
            draft_offerings="Private Draft Item | ₹999",
        )

        response = self.page("alpha.example.org")

        self.assertEqual(response.status_code, 200)

        offerings = response.json()["offerings"]

        self.assertEqual(
            offerings,
            [
                {
                    "name": "Paneer Tikka",
                    "detail": "₹240",
                    "image_url": "",
                },
            ],
        )

        self.assertNotContains(
            response,
            "Private Draft Item",
        )

    def test_published_navigation_response_contract(self):
        Website.objects.filter(
            tenant__slug="alpha",
        ).update(
            published_menu_style="brand-store",
            published_logo_url="https://example.org/logo.png",
            published_announcement="Published announcement",
            published_hero_image_url=(
                "https://example.org/hero.jpg"
            ),
            published_whatsapp_number="919876543210",
        )

        response = self.page("alpha.example.org")

        self.assertEqual(response.status_code, 200)

        data = response.json()
        navigation = data["navigation"]

        self.assertIsInstance(navigation, dict)

        self.assertTrue(
            {
                "style",
                "logo_url",
                "announcement",
                "links",
                "mobile_bottom_bar",
            }.issubset(navigation),
        )

        self.assertEqual(
            navigation["style"],
            "brand-store",
        )
        self.assertEqual(
            navigation["logo_url"],
            "https://example.org/logo.png",
        )
        self.assertEqual(
            navigation["announcement"],
            "Published announcement",
        )

        self.assertIsInstance(navigation["links"], list)
        self.assertTrue(navigation["links"])

        self.assertIsInstance(
            navigation["mobile_bottom_bar"],
            bool,
        )

        for link in navigation["links"]:
            self.assertTrue(
                {"label", "href"}.issubset(link),
            )
            self.assertIsInstance(link["label"], str)
            self.assertIsInstance(link["href"], str)

        self.assertEqual(
            data["hero_image_url"],
            "https://example.org/hero.jpg",
        )
        self.assertEqual(
            data["whatsapp_url"],
            "https://wa.me/919876543210",
        )

    def test_not_found_response_contract(self):
        for host in (
            "",
            "https://example.org",
            "example.org:65536",
            "unknown.example.org",
            "inactive.example.org",
            "unpublished.example.org",
            "missing.example.org",
        ):
            with self.subTest(host=host):
                response = self.page(host)

                self.assertEqual(response.status_code, 404)

                self.assertEqual(
                    response.json(),
                    {"detail": "Website not found."},
                )
