
from uuid import uuid4

from django.contrib.auth import get_user_model

from kernel.models import Capability, Membership, Role
from kernel.policy import TenantContext, VIEW_SITE
from tenancy.models import BusinessType, Tenant


class KernelTestFixtures:

    @classmethod
    def setUpTestData(cls):
        business_type = BusinessType.objects.create(
            slug="test-business",
            name="Test Business",
        )

        cls.tenant = Tenant.objects.create(
            slug="tenant-a",
            name="Tenant A",
            business_type=business_type,
        )

        cls.other_tenant = Tenant.objects.create(
            slug="tenant-b",
            name="Tenant B",
            business_type=business_type,
        )

        cls.user = get_user_model().objects.create_user(
            username="kernel_test_user",
        )

        cls.role = Role.objects.create(
            tenant=cls.tenant,
            name="Viewer",
        )

        capability = Capability.objects.create(
            code=VIEW_SITE,
        )

        cls.role.capabilities.add(capability)

        cls.membership = Membership.objects.create(
            user=cls.user,
            role=cls.role,
        )

    def context(self, tenant=None):
        return TenantContext(
            tenant_id=(tenant or self.tenant).pk,
            actor_id=self.user.pk,
            request_id=uuid4(),
        )

