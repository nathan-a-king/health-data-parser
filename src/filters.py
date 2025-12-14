"""Filtering logic for health data"""

from datetime import datetime

from dateutil.parser import parse as parse_date_util

from .models import BaseHealthElement


class HealthDataFilter:
    """Filters health elements by date range and type"""

    def __init__(
        self,
        start_date: datetime | None = None,
        end_date: datetime | None = None,
        selected_types: set[tuple[str, str]] | None = None,
    ):
        self.start_date = start_date
        self.end_date = end_date
        self.selected_types = selected_types or set()

    def matches_date_range(self, element: BaseHealthElement) -> bool:
        """Check if element's date falls within the specified range"""
        if not element.date_for_filtering:
            return False

        # Normalize to date-only comparison to avoid timezone issues
        element_date = element.date_for_filtering.date()

        if self.start_date:
            start_date = (
                self.start_date.date() if hasattr(self.start_date, "date") else self.start_date
            )
            if element_date < start_date:
                return False

        if self.end_date:
            end_date = self.end_date.date() if hasattr(self.end_date, "date") else self.end_date
            if element_date > end_date:
                return False

        return True

    def matches_type(self, element: BaseHealthElement) -> bool:
        """Check if element matches selected types"""
        if not self.selected_types:
            return True

        # Determine the subtype based on element type
        if element.element_type == "Record":
            subtype = element.type
        elif element.element_type == "Workout":
            subtype = element.workout_activity_type
        elif element.element_type == "ActivitySummary":
            subtype = "ActivitySummary"
        elif element.element_type == "Audiogram":
            subtype = "Audiogram"
        else:
            return False

        return (element.element_type, subtype) in self.selected_types

    def should_include(self, element: BaseHealthElement) -> bool:
        """Check if element should be included in export"""
        return self.matches_date_range(element) and self.matches_type(element)


def parse_date_arg(date_str: str) -> datetime:
    """
    Parse date argument from command line.
    Supports various formats: '2024-01-15', 'Jan 15 2024', etc.

    Args:
        date_str: Date string to parse

    Returns:
        datetime object

    Raises:
        ValueError: If date format is invalid
    """
    try:
        return parse_date_util(date_str)
    except Exception as e:
        raise ValueError(f"Invalid date format '{date_str}': {e}")
