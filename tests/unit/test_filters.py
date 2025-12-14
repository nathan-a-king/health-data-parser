"""Unit tests for filtering logic."""

from datetime import datetime

import pytest

from src.filters import HealthDataFilter, parse_date_arg
from src.models import ActivitySummary, Audiogram, HealthRecord, Workout


class TestHealthDataFilter:
    """Tests for HealthDataFilter class."""

    def test_initialization(self) -> None:
        """Test filter initialization with default values."""
        filter_obj = HealthDataFilter()
        assert filter_obj.start_date is None
        assert filter_obj.end_date is None
        assert filter_obj.selected_types == set()

    def test_initialization_with_dates(self) -> None:
        """Test filter initialization with date range."""
        start = datetime(2024, 6, 1)
        end = datetime(2024, 6, 30)
        filter_obj = HealthDataFilter(start_date=start, end_date=end)
        assert filter_obj.start_date == start
        assert filter_obj.end_date == end

    def test_initialization_with_types(self) -> None:
        """Test filter initialization with selected types."""
        types = {("Record", "HKQuantityTypeIdentifierHeartRate")}
        filter_obj = HealthDataFilter(selected_types=types)
        assert filter_obj.selected_types == types

    def test_matches_date_range_within_bounds(self) -> None:
        """Test element date within range returns True."""
        filter_obj = HealthDataFilter(
            start_date=datetime(2024, 6, 1), end_date=datetime(2024, 6, 30)
        )
        record = HealthRecord(
            type="HKQuantityTypeIdentifierHeartRate",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 15, 10, 30, 0),
            end_date=datetime(2024, 6, 15, 10, 30, 0),
        )
        assert filter_obj.matches_date_range(record) is True

    def test_matches_date_range_before_start(self) -> None:
        """Test element date before start returns False."""
        filter_obj = HealthDataFilter(start_date=datetime(2024, 6, 10))
        record = HealthRecord(
            type="HKQuantityTypeIdentifierHeartRate",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 5, 10, 30, 0),
            end_date=datetime(2024, 6, 5, 10, 30, 0),
        )
        assert filter_obj.matches_date_range(record) is False

    def test_matches_date_range_after_end(self) -> None:
        """Test element date after end returns False."""
        filter_obj = HealthDataFilter(end_date=datetime(2024, 6, 10))
        record = HealthRecord(
            type="HKQuantityTypeIdentifierHeartRate",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 15, 10, 30, 0),
            end_date=datetime(2024, 6, 15, 10, 30, 0),
        )
        assert filter_obj.matches_date_range(record) is False

    def test_matches_date_range_exact_start_boundary(self) -> None:
        """Test element on exact start date returns True."""
        filter_obj = HealthDataFilter(start_date=datetime(2024, 6, 15))
        record = HealthRecord(
            type="HKQuantityTypeIdentifierHeartRate",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 15, 10, 30, 0),
            end_date=datetime(2024, 6, 15, 10, 30, 0),
        )
        assert filter_obj.matches_date_range(record) is True

    def test_matches_date_range_exact_end_boundary(self) -> None:
        """Test element on exact end date returns True."""
        filter_obj = HealthDataFilter(end_date=datetime(2024, 6, 15))
        record = HealthRecord(
            type="HKQuantityTypeIdentifierHeartRate",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 15, 10, 30, 0),
            end_date=datetime(2024, 6, 15, 10, 30, 0),
        )
        assert filter_obj.matches_date_range(record) is True

    def test_matches_date_range_with_none_date(self) -> None:
        """Test element with None date_for_filtering returns False."""
        filter_obj = HealthDataFilter(
            start_date=datetime(2024, 6, 1), end_date=datetime(2024, 6, 30)
        )
        # Create ActivitySummary with invalid date to get None date_for_filtering
        summary = ActivitySummary(date_components="invalid-date", active_energy_burned="100")
        assert summary.date_for_filtering is None
        assert filter_obj.matches_date_range(summary) is False

    def test_matches_date_range_no_start_date(self) -> None:
        """Test date matching with only end date specified."""
        filter_obj = HealthDataFilter(end_date=datetime(2024, 6, 30))
        record = HealthRecord(
            type="HKQuantityTypeIdentifierHeartRate",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 15, 10, 30, 0),
            end_date=datetime(2024, 6, 15, 10, 30, 0),
        )
        assert filter_obj.matches_date_range(record) is True

    def test_matches_date_range_no_end_date(self) -> None:
        """Test date matching with only start date specified."""
        filter_obj = HealthDataFilter(start_date=datetime(2024, 6, 1))
        record = HealthRecord(
            type="HKQuantityTypeIdentifierHeartRate",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 15, 10, 30, 0),
            end_date=datetime(2024, 6, 15, 10, 30, 0),
        )
        assert filter_obj.matches_date_range(record) is True

    def test_matches_type_record(self) -> None:
        """Test type matching for Record element."""
        filter_obj = HealthDataFilter(
            selected_types={("Record", "HKQuantityTypeIdentifierHeartRate")}
        )
        record = HealthRecord(
            type="HKQuantityTypeIdentifierHeartRate",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 15, 10, 30, 0),
            end_date=datetime(2024, 6, 15, 10, 30, 0),
        )
        assert filter_obj.matches_type(record) is True

    def test_matches_type_record_not_selected(self) -> None:
        """Test Record not matching when type not selected."""
        filter_obj = HealthDataFilter(
            selected_types={("Record", "HKQuantityTypeIdentifierStepCount")}
        )
        record = HealthRecord(
            type="HKQuantityTypeIdentifierHeartRate",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 15, 10, 30, 0),
            end_date=datetime(2024, 6, 15, 10, 30, 0),
        )
        assert filter_obj.matches_type(record) is False

    def test_matches_type_workout(self) -> None:
        """Test type matching for Workout element."""
        filter_obj = HealthDataFilter(selected_types={("Workout", "HKWorkoutActivityTypeRunning")})
        workout = Workout(
            workout_activity_type="HKWorkoutActivityTypeRunning",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 15, 6, 0, 0),
            end_date=datetime(2024, 6, 15, 6, 45, 30),
        )
        assert filter_obj.matches_type(workout) is True

    def test_matches_type_activity_summary(self) -> None:
        """Test type matching for ActivitySummary element."""
        filter_obj = HealthDataFilter(selected_types={("ActivitySummary", "ActivitySummary")})
        summary = ActivitySummary(date_components="2024-06-15", active_energy_burned="550.5")
        assert filter_obj.matches_type(summary) is True

    def test_matches_type_audiogram(self) -> None:
        """Test type matching for Audiogram element."""
        filter_obj = HealthDataFilter(selected_types={("Audiogram", "Audiogram")})
        audiogram = Audiogram(
            type="Audiogram",
            source_name="Health App",
            start_date=datetime(2024, 5, 10, 14, 0, 0),
            end_date=datetime(2024, 5, 10, 14, 30, 0),
        )
        assert filter_obj.matches_type(audiogram) is True

    def test_matches_type_empty_selection_includes_all(self) -> None:
        """Test that empty type selection matches all elements."""
        filter_obj = HealthDataFilter(selected_types=set())
        record = HealthRecord(
            type="HKQuantityTypeIdentifierHeartRate",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 15, 10, 30, 0),
            end_date=datetime(2024, 6, 15, 10, 30, 0),
        )
        assert filter_obj.matches_type(record) is True

    def test_matches_type_none_selection_includes_all(self) -> None:
        """Test that None type selection (default) matches all elements."""
        filter_obj = HealthDataFilter()
        record = HealthRecord(
            type="HKQuantityTypeIdentifierHeartRate",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 15, 10, 30, 0),
            end_date=datetime(2024, 6, 15, 10, 30, 0),
        )
        assert filter_obj.matches_type(record) is True

    def test_should_include_both_conditions_true(self) -> None:
        """Test should_include when both date and type match."""
        filter_obj = HealthDataFilter(
            start_date=datetime(2024, 6, 1),
            end_date=datetime(2024, 6, 30),
            selected_types={("Record", "HKQuantityTypeIdentifierHeartRate")},
        )
        record = HealthRecord(
            type="HKQuantityTypeIdentifierHeartRate",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 15, 10, 30, 0),
            end_date=datetime(2024, 6, 15, 10, 30, 0),
        )
        assert filter_obj.should_include(record) is True

    def test_should_include_date_fails(self) -> None:
        """Test should_include returns False when date doesn't match."""
        filter_obj = HealthDataFilter(
            start_date=datetime(2024, 7, 1),
            selected_types={("Record", "HKQuantityTypeIdentifierHeartRate")},
        )
        record = HealthRecord(
            type="HKQuantityTypeIdentifierHeartRate",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 15, 10, 30, 0),
            end_date=datetime(2024, 6, 15, 10, 30, 0),
        )
        assert filter_obj.should_include(record) is False

    def test_should_include_type_fails(self) -> None:
        """Test should_include returns False when type doesn't match."""
        filter_obj = HealthDataFilter(
            start_date=datetime(2024, 6, 1),
            end_date=datetime(2024, 6, 30),
            selected_types={("Record", "HKQuantityTypeIdentifierStepCount")},
        )
        record = HealthRecord(
            type="HKQuantityTypeIdentifierHeartRate",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 15, 10, 30, 0),
            end_date=datetime(2024, 6, 15, 10, 30, 0),
        )
        assert filter_obj.should_include(record) is False


class TestParseDateArg:
    """Tests for parse_date_arg function."""

    def test_parse_date_arg_iso_format(self) -> None:
        """Test parsing ISO format date."""
        result = parse_date_arg("2024-06-15")
        assert isinstance(result, datetime)
        assert result.year == 2024
        assert result.month == 6
        assert result.day == 15

    def test_parse_date_arg_various_formats(self) -> None:
        """Test parsing various date formats."""
        test_cases = [
            ("2024-06-15", (2024, 6, 15)),
            ("Jun 15 2024", (2024, 6, 15)),
            ("15 June 2024", (2024, 6, 15)),
            ("2024/06/15", (2024, 6, 15)),
        ]
        for date_str, expected in test_cases:
            result = parse_date_arg(date_str)
            assert result.year == expected[0]
            assert result.month == expected[1]
            assert result.day == expected[2]

    def test_parse_date_arg_with_time(self) -> None:
        """Test parsing date with time component."""
        result = parse_date_arg("2024-06-15 10:30:00")
        assert result.year == 2024
        assert result.month == 6
        assert result.day == 15
        assert result.hour == 10
        assert result.minute == 30

    def test_parse_date_arg_invalid_raises_error(self) -> None:
        """Test parsing invalid date raises ValueError."""
        with pytest.raises(ValueError) as exc_info:
            parse_date_arg("not a valid date")
        assert "Invalid date format" in str(exc_info.value)

    def test_parse_date_arg_empty_string_raises_error(self) -> None:
        """Test parsing empty string raises ValueError."""
        with pytest.raises(ValueError) as exc_info:
            parse_date_arg("")
        assert "Invalid date format" in str(exc_info.value)
