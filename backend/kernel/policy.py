from dataclasses import dataclass
from uuid import UUID

from django.core.exceptions import PermissionDenied

from .models import Membership
from .resources import ResourceRef, ResourceScope



VIEW_SITE = "website.view"
EDIT_SITE = "website.edit"
PUBLISH_SITE = "website.publish"
PLATFORM_SUPPORT_GROUP = "Platform Support"
CAPABILITIES = (VIEW_SITE, EDIT_SITE, PUBLISH_SITE)



@dataclass(frozen=True)
class TenantContext:
    tenant_id: int
    actor_id: int
    request_id: UUID
    effective_actor_id: int | None = None
    elevation_id: UUID | None = None

    def __post_init__(self):
        if type(self.tenant_id) is not int or self.tenant_id <= 0:
            raise ValueError("Invalid tenant identity.")

        if type(self.actor_id) is not int or self.actor_id <= 0:
            raise ValueError("Invalid actor identity.")

        if not isinstance(self.request_id, UUID):
            raise ValueError("Invalid request identity.")

        if self.effective_actor_id is None:
            object.__setattr__(
                self,
                "effective_actor_id",
                self.actor_id,
            )

        if (
            type(self.effective_actor_id) is not int
            or self.effective_actor_id <= 0
        ):
            raise ValueError("Invalid effective actor identity.")

        if self.effective_actor_id != self.actor_id:
            raise PermissionDenied(
                "Identity delegation is not supported."
            )

        if self.elevation_id is not None:
            raise PermissionDenied(
                "Elevated access is not supported."
            )


def can_manage_platform(user):
    return user.is_authenticated and user.is_active and user.is_staff and user.is_superuser


def can_access_platform(user):
    if can_manage_platform(user):
        return True
    return (
        user.is_authenticated and user.is_active and user.is_staff
        and user.groups.filter(name=PLATFORM_SUPPORT_GROUP).exists()
    )


def accessible_tenant_ids(user):
    if not user.is_authenticated or not user.is_active:
        return Membership.objects.none().values("role__tenant_id")

    return Membership.objects.filter(
        user=user,
        user__is_active=True,
        role__tenant__active=True,
        role__capabilities__code=VIEW_SITE,
    ).values("role__tenant_id").distinct()


def allowed(context, capability):
    if not isinstance(context, TenantContext):
        return False

    if capability not in CAPABILITIES:
        return False

    return Membership.objects.filter(
        user_id=context.effective_actor_id,
        user__is_active=True,
        role__tenant_id=context.tenant_id,
        role__tenant__active=True,
        role__capabilities__code=capability,
    ).exists()


def require(context, capability):
    if not allowed(context, capability):
        raise PermissionDenied


def allowed_resource(context, capability, resource):
    if not isinstance(context, TenantContext):
        return False

    if not isinstance(resource, ResourceRef):
        return False

    if resource.tenant_id != context.tenant_id:
        return False

    if resource.scope != ResourceScope.TENANT:
        return False

    return allowed(context, capability)


def require_resource(context, capability, resource):
    if not allowed_resource(context, capability, resource):
        raise PermissionDenied("Resource access denied.")
