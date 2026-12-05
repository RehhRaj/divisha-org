import re
from http import HTTPStatus
from ipaddress import ip_address
from typing import Literal

from django.conf import settings
from ninja import NinjaAPI, Schema
from tenancy.models import Domain

from .models import LandingPage, Website
from .navigation import resolve_navigation
from .registry import TEMPLATES


class TemplatePresentation(Schema):
    layout: str
    palette: str


class Offering(Schema):
    name: str
    detail: str = ""
    image_url: str = ""


class NavigationLink(Schema):
    label: str
    href: str


class Navigation(Schema):
    style: str
    logo_url: str | None
    announcement: str
    links: list[NavigationLink]
    mobile_bottom_bar: bool


class PublishedPage(Schema):
    design: str = ""
    story_image_url: str = ""
    title: str
    site_name: str
    description: str
    template: str
    business_type: str
    presentation: TemplatePresentation | None = None
    offerings: list[Offering]
    hours: str
    contact: str
    favicon_url: str | None = None
    hero_image_url: str | None = None
    whatsapp_url: str | None = None
    navigation: Navigation | None = None


class LandingLink(Schema):
    label: str
    href: str


class PublishedLanding(Schema):
    page_type: Literal["platform_landing", "business_landing"]
    title: str
    description: str
    pricing: str
    links: list[LandingLink]


class PageNotFound(Schema):
    detail: str


api = NinjaAPI(
    title="Divisha Websites",
    docs_url="/docs" if settings.DEBUG else None,
    openapi_url="/openapi.json" if settings.DEBUG else None,
)


def normalize_hostname(value: str) -> str | None:
    """Normalize and validate a DNS hostname."""
    if not value or not value.isascii():
        return None

    hostname = value.lower().removesuffix(".")

    if not hostname or len(hostname) > 253:
        return None

    for label in hostname.split("."):
        if not re.fullmatch(
            r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?",
            label,
        ):
            return None

    try:
        ip_address(hostname)
    except ValueError:
        pass
    else:
        return None

    # Reject ambiguous numeric hostnames.
    if hostname.split(".")[-1].isdigit():
        return None

    return hostname


def is_local_hostname(hostname: str) -> bool:
    """Check the configured development domain."""
    local_domain = settings.DIVISHA_LOCAL_DOMAIN

    return (
        hostname == local_domain
        or hostname.endswith(f".{local_domain}")
    )


def parse_request_hostname(host: str) -> str | None:
    """Validate a public website host and optional port."""
    if not host or len(host) > 260:
        return None

    if any(char.isspace() for char in host):
        return None

    hostname_value, separator, port_value = host.partition(":")

    hostname = normalize_hostname(hostname_value)

    if hostname is None:
        return None

    port = None

    if separator:
        if not re.fullmatch(r"[0-9]{1,5}", port_value):
            return None

        port = int(port_value)

        if not 1 <= port <= 65535:
            return None

    if is_local_hostname(hostname):
        if not settings.DIVISHA_LOCAL:
            return None

        if port is not None and (
            port != settings.DIVISHA_FRONTEND_DEV_PORT
        ):
            return None

    else:
        if (
            hostname == "localhost"
            or hostname.endswith(".localhost")
        ):
            return None

        if "." not in hostname:
            return None

        if port is not None and port != 443:
            return None

    return hostname


@api.get("/page/", response={200: PublishedPage | PublishedLanding, 404: PageNotFound})
def published_page(request, host: str = ""):
    missing = {"detail": "Website not found."}

    hostname = parse_request_hostname(host)

    if hostname is None:
        return HTTPStatus.NOT_FOUND, missing

    tenant_id = (
        Domain.objects.filter(hostname__iexact=hostname)
        .values_list("tenant_id", flat=True)
        .first()
    )

    if tenant_id is None:
        landing = resolve_landing(hostname)

        if landing is None:
            return HTTPStatus.NOT_FOUND, missing

        return landing

    site = (
        Website.objects.select_related(
            "tenant__business_type"
        )
        .filter(
            tenant_id=tenant_id,
            tenant__domains__hostname__iexact=hostname,
            tenant__active=True,
            published_at__isnull=False,
        )
        .first()
    )

    if site is None:
        return HTTPStatus.NOT_FOUND, missing

    business_type = site.tenant.business_type.slug

    variant = next(
        (
            item
            for item in TEMPLATES.get(business_type, ())
            if item.key == site.published_template
        ),
        None,
    )

    return PublishedPage(
        design=site.published_design,
        story_image_url=site.published_story_image_url,
        title=site.published_title,
        site_name=site.tenant.name,
        description=site.published_description,
        template=site.published_template,
        business_type=business_type,
        offerings=[Offering(**card) for card in site.published_cards] or [
            Offering(name=name.strip(), detail=detail.strip())
            for line in site.published_offerings.splitlines()
            if line.strip()
            for name, _, detail in [line.partition("|")]
        ],
        hours=site.published_hours,
        contact=site.published_contact,
        favicon_url=site.published_favicon_url or None,
        hero_image_url=site.published_hero_image_url or None,
        whatsapp_url=(
            f"https://wa.me/{site.published_whatsapp_number}"
            if site.published_whatsapp_number else None
        ),
        navigation=resolve_navigation(site, published=True),
        presentation=(
            TemplatePresentation(
                layout=variant.layout,
                palette=variant.palette,
            )
            if variant else None
        ),
    )


def resolve_landing(hostname: str):
    platform_domain = settings.DIVISHA_PLATFORM_DOMAIN
    local_domain = settings.DIVISHA_LOCAL_DOMAIN

    local = is_local_hostname(hostname)

    if local:
        if not settings.DIVISHA_LOCAL:
            return None

        if hostname == local_domain:
            hostname = platform_domain
        else:
            prefix = hostname.removesuffix(
                f".{local_domain}"
            )

            hostname = f"{prefix}.{platform_domain}"

    elif hostname in settings.DIVISHA_PLATFORM_ALIASES:
        hostname = platform_domain

    published_pages = LandingPage.objects.filter(
        published_at__isnull=False,
    )

    page = published_pages.filter(
        hostname=hostname,
    ).first()

    if page is None:
        return None

    links = []

    if page.business_type_id is None:
        business_pages = (
            published_pages.filter(
                business_type__isnull=False,
            )
            .select_related("business_type")
            .order_by("business_type__name")
        )

        for business_page in business_pages:
            host = normalize_hostname(
                business_page.hostname
            )

            if host is None or "." not in host:
                continue

            if (
                is_local_hostname(host)
                or host.endswith(".localhost")
            ):
                continue

            href = f"https://{host}/"

            if local and host.endswith(
                f".{platform_domain}"
            ):
                prefix = host.removesuffix(
                    f".{platform_domain}"
                )

                local_host = f"{prefix}.{local_domain}"

                if normalize_hostname(local_host) is None:
                    continue

                href = (
                    f"{settings.DIVISHA_FRONTEND_DEV_SCHEME}://"
                    f"{local_host}:"
                    f"{settings.DIVISHA_FRONTEND_DEV_PORT}/"
                )

            links.append(
                LandingLink(
                    label=business_page.business_type.name,
                    href=href,
                )
            )

    return PublishedLanding(
        page_type=(
            "platform_landing"
            if page.business_type_id is None
            else "business_landing"
        ),
        title=page.published_title,
        description=page.published_description,
        pricing=page.published_pricing,
        links=links,
    )
