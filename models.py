"""
Object-oriented models for users, campuses, and resources.
Demonstrates inheritance, encapsulation, and polymorphism for role-based access.
"""

from abc import ABC, abstractmethod


class User(ABC):
    """Base user with encapsulated credentials and identity."""

    def __init__(self, user_id, username, full_name, role, campus_id=None):
        self._user_id = user_id
        self._username = username
        self._full_name = full_name
        self._role = role
        self._campus_id = campus_id

    @property
    def user_id(self):
        return self._user_id

    @property
    def username(self):
        return self._username

    @property
    def full_name(self):
        return self._full_name

    @property
    def role(self):
        return self._role

    @property
    def campus_id(self):
        return self._campus_id

    @abstractmethod
    def get_permissions(self):
        """Return a set of permission strings for this role."""
        pass

    def has_permission(self, permission: str) -> bool:
        return permission in self.get_permissions()

    def display_info(self) -> str:
        return f"{self._full_name} ({self._role})"

    @staticmethod
    def from_record(record: dict):
        """Factory: build the correct subclass from a database row."""
        role = record["role"]
        common = {
            "user_id": record["user_id"],
            "username": record["username"],
            "full_name": record["full_name"],
            "role": role,
            "campus_id": record["campus_id"],
        }
        if role == "Lecturer":
            return Lecturer(**common)
        if role == "Campus Administrator":
            return CampusAdministrator(**common)
        if role == "System Operator":
            return SystemOperator(**common)
        raise ValueError(f"Unknown role: {role}")


class Lecturer(User):
    """Academic staff who books resources for teaching."""

    def get_permissions(self):
        return {
            "book_resource",
            "view_own_bookings",
            "cancel_own_booking",
            "view_availability",
            "select_campus",
        }


class CampusAdministrator(User):
    """Manages resources and bookings for one assigned campus."""

    def get_permissions(self):
        return {
            "manage_resources",
            "view_campus_bookings",
            "view_availability",
            "view_campus_reports",
            "select_campus",
        }

    def can_manage_campus(self, campus_id: int) -> bool:
        """Administrators may only manage their assigned campus."""
        return self._campus_id is not None and self._campus_id == campus_id


class SystemOperator(User):
    """Institutional management with system-wide access."""

    def get_permissions(self):
        return {
            "view_all_bookings",
            "view_all_resources",
            "view_campus_reports",
            "view_cross_campus_reports",
            "view_availability",
            "select_campus",
            "manage_resources",
        }


class Campus:
    """Campus entity stored/managed as an object backed by dictionary data."""

    def __init__(self, campus_id, name, location, policy_key):
        self.campus_id = campus_id
        self.name = name
        self.location = location
        self.policy_key = policy_key

    def to_dict(self):
        return {
            "campus_id": self.campus_id,
            "name": self.name,
            "location": self.location,
            "policy_key": self.policy_key,
        }

    @staticmethod
    def from_record(record: dict):
        return Campus(
            record["campus_id"],
            record["name"],
            record["location"],
            record["policy_key"],
        )


class Resource:
    """Campus resource with a unique code within its campus."""

    def __init__(self, resource_id, campus_id, resource_code, name, resource_type, description=""):
        self.resource_id = resource_id
        self.campus_id = campus_id
        self.resource_code = resource_code
        self.name = name
        self.resource_type = resource_type
        self.description = description

    def to_dict(self):
        return {
            "resource_id": self.resource_id,
            "campus_id": self.campus_id,
            "resource_code": self.resource_code,
            "name": self.name,
            "resource_type": self.resource_type,
            "description": self.description,
        }

    @staticmethod
    def from_record(record: dict):
        return Resource(
            record["resource_id"],
            record["campus_id"],
            record["resource_code"],
            record["name"],
            record["resource_type"],
            record.get("description") or "",
        )
