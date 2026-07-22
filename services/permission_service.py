"""AEGIS Sentinel - Permission & Role-Based Access Control Service

Provides role capability querying, module visibility permissions, and access verification.
"""

from typing import List
from config.constants import ROLE_PERMISSIONS_MAP, DEFAULT_ROLES
from config.logger import get_logger

logger = get_logger()


class PermissionService:
    """RBAC Permission & Capability Verifier."""

    @staticmethod
    def get_allowed_modules_for_role(role_name: str) -> List[str]:
        """Return list of allowed module IDs for given role name."""
        allowed = ROLE_PERMISSIONS_MAP.get(role_name)
        if allowed is None:
            logger.warning(f"Unknown role '{role_name}'. Defaulting to Viewer permissions.")
            return ROLE_PERMISSIONS_MAP["Viewer"]
        return allowed

    @classmethod
    def has_permission(cls, role_name: str, module_id: str) -> bool:
        """Verify if role has access permission for target module."""
        allowed = cls.get_allowed_modules_for_role(role_name)
        return module_id in allowed

    @staticmethod
    def get_available_roles() -> List[str]:
        """Return list of supported system roles."""
        return DEFAULT_ROLES
