
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone

from kernel.models import AuditEvent
from kernel.policy import (
    EDIT_SITE,
    PUBLISH_SITE,
    VIEW_SITE,
    require,
    require_resource,
)

from .models import Website
from .resources import website_resource


MENU_FIELDS = (
    "menu_style",
    "logo_url",
    "announcement",
    "hero_image_url",
    "whatsapp_number",
    "design",
    "cards",
    "story_image_url",
)


def read_site(context):
    # Step 1: Verify tenant-level capability.
    require(context, VIEW_SITE)

    # Step 2: Retrieve the tenant-owned website.
    site = get_object_or_404(
        Website,
        tenant_id=context.tenant_id,
    )

    # Step 3: Verify resource-level authorization.
    require_resource(
        context,
        VIEW_SITE,
        website_resource(site),
    )

    # Step 4: Return the authorized resource.
    return site


@transaction.atomic
def update_site(context, action, fields=None):
    # Step 1: Reject unsupported write operations.
    if action not in (EDIT_SITE, PUBLISH_SITE):
        raise ValueError("Unsupported website action.")

    # Step 2: Verify tenant-level capability.
    require(context, action)

    # Step 3: Retrieve and lock the tenant-owned website.
    site = get_object_or_404(
        Website.objects.select_for_update(),
        tenant_id=context.tenant_id,
    )

    # Step 4: Verify resource-level authorization.
    require_resource(
        context,
        action,
        website_resource(site),
    )

    # Step 5: Apply the authorized business operation.
    if action == EDIT_SITE:
        site.draft_title = fields["draft_title"]
        site.draft_description = fields["draft_description"]
        site.template = fields.get("template", site.template)

        changes = [
            "draft_title",
            "draft_description",
            "template",
        ]

        for field in (
            "draft_offerings",
            "draft_hours",
            "draft_contact",
            "draft_favicon_url",
            *(f"draft_{name}" for name in MENU_FIELDS),
        ):
            if field in fields:
                setattr(site, field, fields[field])
                changes.append(field)

    elif action == PUBLISH_SITE:
        site.published_template = site.template
        site.published_title = site.draft_title
        site.published_description = site.draft_description
        site.published_at = timezone.now()
        site.published_offerings = site.draft_offerings
        site.published_hours = site.draft_hours
        site.published_contact = site.draft_contact
        site.published_favicon_url = site.draft_favicon_url

        changes = [
            "published_template",
            "published_title",
            "published_description",
            "published_at",
            "published_offerings",
            "published_hours",
            "published_contact",
            "published_favicon_url",
        ]

        for name in MENU_FIELDS:
            field = f"published_{name}"
            setattr(
                site,
                field,
                getattr(site, f"draft_{name}"),
            )
            changes.append(field)

    # Step 6: Validate before persistence.
    site.full_clean()

    # Step 7: Persist the authorized changes.
    site.save(
        update_fields=[*changes, "updated_at"]
    )

    # Step 8: Record the audit event.
    AuditEvent.objects.create(
        tenant_id=context.tenant_id,
        actor_id=context.actor_id,
        action=action,
        target_id=site.pk,
        request_id=context.request_id,
    )
