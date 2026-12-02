
from kernel.resources import ResourceRef, ResourceScope

from .models import Website


def website_resource(site: Website) -> ResourceRef:
    if not isinstance(site, Website):
        raise TypeError("Expected a Website instance.")

    if site.pk is None or site._state.adding:
        raise ValueError("Website must be persisted.")

    return ResourceRef(
        tenant_id=site.tenant_id,
        resource_type="website",
        resource_id=site.pk,
        scope=ResourceScope.TENANT,
    )
