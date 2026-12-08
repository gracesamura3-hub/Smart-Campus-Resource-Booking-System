"""
Campus-specific booking policies.

Booking rules are separated from core booking logic so new campuses
or rule sets can be added with minimal changes to the rest of the system.
"""

from abc import ABC, abstractmethod
from datetime import datetime


class BookingPolicy(ABC):
    """Abstract booking policy applied automatically for a selected campus."""

    @property
    @abstractmethod
    def policy_name(self) -> str:
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        pass

    @abstractmethod
    def max_duration_hours(self) -> float:
        pass

    @abstractmethod
    def allowed_hours(self):
        """Return (earliest_start 'HH:MM', latest_end 'HH:MM')."""
        pass

    def validate(self, booking_date: str, start_time: str, duration_hours: float):
        """
        Validate a proposed booking against this campus policy.
        Returns (ok: bool, message: str).
        """
        try:
            duration = float(duration_hours)
        except (TypeError, ValueError):
            return False, "Duration must be a number."

        if duration <= 0:
            return False, "Duration must be greater than zero."

        max_d = self.max_duration_hours()
        if duration > max_d:
            return False, f"Maximum booking duration for this campus is {max_d} hour(s)."

        try:
            start_h, start_m = map(int, start_time.split(":"))
        except (ValueError, AttributeError):
            return False, "Start time must be in HH:MM format."

        start_minutes = start_h * 60 + start_m
        end_minutes = start_minutes + int(duration * 60)

        earliest, latest = self.allowed_hours()
        eh, em = map(int, earliest.split(":"))
        lh, lm = map(int, latest.split(":"))
        earliest_m = eh * 60 + em
        latest_m = lh * 60 + lm

        if start_minutes < earliest_m:
            return False, f"Bookings may not start before {earliest} at this campus."

        if end_minutes > latest_m:
            return False, f"Bookings must end by {latest} at this campus."

        # Optional: reject past dates
        try:
            booking_dt = datetime.strptime(f"{booking_date} {start_time}", "%Y-%m-%d %H:%M")
        except ValueError:
            return False, "Invalid date or time format. Use YYYY-MM-DD and HH:MM."

        if booking_dt < datetime.now():
            return False, "Cannot book a time slot in the past."

        return True, "Booking complies with campus policy."


class JohannesburgPolicy(BookingPolicy):
    """Strict daytime policy: short sessions during core teaching hours."""

    @property
    def policy_name(self):
        return "Johannesburg – Core Hours (Strict)"

    @property
    def description(self):
        return (
            "Max 2 hours per session. Bookings allowed 08:00–16:00 only. "
            "Designed for high-demand lecture blocks."
        )

    def max_duration_hours(self):
        return 2.0

    def allowed_hours(self):
        return "08:00", "16:00"


class CapeTownPolicy(BookingPolicy):
    """Extended evening access with moderate session length."""

    @property
    def policy_name(self):
        return "Cape Town – Extended Access"

    @property
    def description(self):
        return (
            "Max 3 hours per session. Bookings allowed 07:00–19:00. "
            "Supports evening classes and multimedia events."
        )

    def max_duration_hours(self):
        return 3.0

    def allowed_hours(self):
        return "07:00", "19:00"


class DurbanPolicy(BookingPolicy):
    """Flexible policy with longer sessions for workshops and seminars."""

    @property
    def policy_name(self):
        return "Durban – Flexible Workshop"

    @property
    def description(self):
        return (
            "Max 4 hours per session. Bookings allowed 08:00–18:00. "
            "Suited to workshops, assessments, and longer seminars."
        )

    def max_duration_hours(self):
        return 4.0

    def allowed_hours(self):
        return "08:00", "18:00"


# Registry: map policy_key (from campuses table) -> policy class
# Adding a new campus policy = add a class + one registry entry.
_POLICY_REGISTRY = {
    "johannesburg": JohannesburgPolicy,
    "cape_town": CapeTownPolicy,
    "durban": DurbanPolicy,
}


def get_policy(policy_key: str) -> BookingPolicy:
    """Return a policy instance for the given campus policy_key."""
    cls = _POLICY_REGISTRY.get(policy_key)
    if cls is None:
        raise KeyError(f"No booking policy registered for key: {policy_key}")
    return cls()


def list_registered_policies():
    """Helpful for reports / future expansion documentation."""
    return {key: cls().policy_name for key, cls in _POLICY_REGISTRY.items()}
