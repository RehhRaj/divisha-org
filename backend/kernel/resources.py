
from dataclasses import dataclass
from enum import StrEnum


class ResourceScope(StrEnum):
    TENANT = "tenant"
    LEGAL_ENTITY = "legal_entity"
    BUSINESS_UNIT = "business_unit"
    BRANCH = "branch"
    DEPARTMENT = "department"
    LOCATION = "location"
    ASSIGNED = "assigned"
    OWN = "own"


@dataclass(frozen=True)
class ResourceRef:
    tenant_id: int
    resource_type: str
    resource_id: int
    scope: ResourceScope = ResourceScope.TENANT

    def __post_init__(self):
        if type(self.tenant_id) is not int or self.tenant_id <= 0:
            raise ValueError("Invalid resource tenant identity.")

        if type(self.resource_id) is not int or self.resource_id <= 0:
            raise ValueError("Invalid resource identity.")

        if (
            not isinstance(self.resource_type, str)
            or not self.resource_type.strip()
        ):
            raise ValueError("Invalid resource type.")

        if not isinstance(self.scope, ResourceScope):
            raise ValueError("Invalid resource scope.")
