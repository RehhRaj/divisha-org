from dataclasses import FrozenInstanceError
from uuid import uuid4

from django.core.exceptions import PermissionDenied
from django.test import SimpleTestCase, TestCase

from kernel.resources import ResourceRef, ResourceScope
from kernel.policy import (
    TenantContext,
    VIEW_SITE,
    EDIT_SITE,
    allowed_resource,
    require_resource,
)
from kernel.test_fixtures import KernelTestFixtures


class ResourceContractTests(SimpleTestCase):

    def test_resource_default_scope(self):
        resource = ResourceRef(1, "website", 10)

        self.assertEqual(
            resource.scope,
            ResourceScope.TENANT,
        )

    def test_resource_is_immutable(self):
        resource = ResourceRef(1, "website", 10)

        with self.assertRaises(FrozenInstanceError):
            resource.tenant_id = 2

    def test_invalid_resource_tenant(self):
        for value in (0, -1, None, "1", True):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    ResourceRef(value, "website", 10)

    def test_invalid_resource_id(self):
        for value in (0, -1, None, "10", True):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    ResourceRef(1, "website", value)

    def test_invalid_resource_type(self):
        for value in ("", " ", None, 10):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    ResourceRef(1, value, 10)

    def test_invalid_resource_scope(self):
        with self.assertRaises(ValueError):
            ResourceRef(
                1, "website", 10, scope="unknown"
            )


class ResourceAuthorizationTests(KernelTestFixtures, TestCase):
    

    def resource(self, tenant=None, scope=ResourceScope.TENANT):
        return ResourceRef(
            tenant_id=(tenant or self.tenant).pk,
            resource_type="website",
            resource_id=1,
            scope=scope,
        )

    def test_valid_resource_access(self):
        self.assertTrue(
            allowed_resource(
                self.context(),
                VIEW_SITE,
                self.resource(),
            )
        )

    def test_cross_tenant_resource_denied(self):
        self.assertFalse(
            allowed_resource(
                self.context(),
                VIEW_SITE,
                self.resource(self.other_tenant),
            )
        )

    def test_missing_resource_capability_denied(self):
        self.assertFalse(
            allowed_resource(
                self.context(),
                EDIT_SITE,
                self.resource(),
            )
        )

    def test_unsupported_resource_scopes_denied(self):
        for scope in ResourceScope:
            if scope == ResourceScope.TENANT:
                continue

            with self.subTest(scope=scope):
                self.assertFalse(
                    allowed_resource(
                        self.context(),
                        VIEW_SITE,
                        self.resource(scope=scope),
                    )
                )

    def test_invalid_resource_denied(self):
        self.assertFalse(
            allowed_resource(
                self.context(),
                VIEW_SITE,
                None,
            )
        )

    def test_invalid_resource_context_denied(self):
        self.assertFalse(
            allowed_resource(
                None,
                VIEW_SITE,
                self.resource(),
            )
        )

    def test_revoked_resource_membership_denied(self):
        context = self.context()
        resource = self.resource()

        self.membership.delete()

        self.assertFalse(
            allowed_resource(
                context,
                VIEW_SITE,
                resource,
            )
        )

    def test_require_resource_denies_cross_tenant(self):
        with self.assertRaises(PermissionDenied):
            require_resource(
                self.context(),
                VIEW_SITE,
                self.resource(self.other_tenant),
            )

    def test_require_resource_allows_valid_access(self):
        require_resource(
            self.context(),
            VIEW_SITE,
            self.resource(),
        )
