
from uuid import uuid4

from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import PermissionDenied
from django.test import TestCase

from dataclasses import FrozenInstanceError

from kernel.models import Capability
from kernel.policy import (
    TenantContext,
    VIEW_SITE,
    EDIT_SITE,
    allowed,
    require,
    accessible_tenant_ids,
)

from kernel.test_fixtures import KernelTestFixtures



class KernelPolicyTests(KernelTestFixtures, TestCase):
    
    def test_valid_membership_allows_access(self):
        self.assertTrue(
            allowed(self.context(), VIEW_SITE)
        )

    def test_missing_capability_denies_access(self):
        self.assertFalse(
            allowed(self.context(), EDIT_SITE)
        )

    def test_cross_tenant_access_is_denied(self):
        self.assertFalse(
            allowed(
                self.context(self.other_tenant),
                VIEW_SITE,
            )
        )

    def test_inactive_user_is_denied(self):
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])

        self.assertFalse(
            allowed(self.context(), VIEW_SITE)
        )

        self.assertFalse(
            accessible_tenant_ids(self.user).exists()
        )

    def test_inactive_tenant_is_denied(self):
        self.tenant.active = False
        self.tenant.save(update_fields=["active"])

        self.assertFalse(
            allowed(self.context(), VIEW_SITE)
        )

    def test_revoked_membership_is_denied(self):
        context = self.context()

        self.assertTrue(allowed(context, VIEW_SITE))

        self.membership.delete()

        self.assertFalse(allowed(context, VIEW_SITE))

    def test_unknown_capability_is_denied(self):
        capability = Capability.objects.create(
            code="unknown.permission",
        )

        self.role.capabilities.add(capability)

        self.assertFalse(
            allowed(
                self.context(),
                "unknown.permission",
            )
        )

    def test_invalid_context_is_denied(self):
        self.assertFalse(
            allowed(None, VIEW_SITE)
        )

    def test_anonymous_user_has_no_accessible_tenants(self):
        self.assertFalse(
            accessible_tenant_ids(
                AnonymousUser()
            ).exists()
        )

    def test_require_raises_permission_denied(self):
        with self.assertRaises(PermissionDenied):
            require(self.context(), EDIT_SITE)



class TenantContextTests(TestCase):

    def test_effective_actor_defaults_to_actor(self):
        context = TenantContext(
            tenant_id=1,
            actor_id=10,
            request_id=uuid4(),
        )

        self.assertEqual(context.effective_actor_id, 10)
        self.assertIsNone(context.elevation_id)

    def test_context_is_immutable(self):
        context = TenantContext(1, 10, uuid4())

        with self.assertRaises(FrozenInstanceError):
            context.tenant_id = 2

    def test_invalid_tenant_identity_is_rejected(self):
        for value in (0, -1, None, "1", True):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    TenantContext(value, 10, uuid4())

    def test_invalid_actor_identity_is_rejected(self):
        for value in (0, -1, None, "10", True):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    TenantContext(1, value, uuid4())

    def test_invalid_request_identity_is_rejected(self):
        with self.assertRaises(ValueError):
            TenantContext(1, 10, "invalid-request-id")

    def test_invalid_effective_actor_is_rejected(self):
        for value in (0, -1, "10", True):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    TenantContext(
                        1,
                        10,
                        uuid4(),
                        effective_actor_id=value,
                    )

    def test_identity_delegation_is_denied(self):
        with self.assertRaises(PermissionDenied):
            TenantContext(
                1,
                10,
                uuid4(),
                effective_actor_id=20,
            )

    def test_unsupported_elevation_is_denied(self):
        with self.assertRaises(PermissionDenied):
            TenantContext(
                1,
                10,
                uuid4(),
                elevation_id=uuid4(),
            )
