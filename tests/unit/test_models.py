"""Unit tests for data models."""

from datetime import datetime

from src.models import (
    ActivitySummary,
    Audiogram,
    HealthRecord,
    MetadataEntry,
    Workout,
    WorkoutEvent,
    WorkoutStatistics,
)


class TestMetadataEntry:
    """Tests for MetadataEntry dataclass."""

    def test_initialization(self) -> None:
        """Test basic initialization of MetadataEntry."""
        entry = MetadataEntry(key="testKey", value="testValue")
        assert entry.key == "testKey"
        assert entry.value == "testValue"


class TestHealthRecord:
    """Tests for HealthRecord dataclass."""

    def test_initialization_minimal_fields(self) -> None:
        """Test HealthRecord with only required fields."""
        record = HealthRecord(
            type="HKQuantityTypeIdentifierHeartRate",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 15, 10, 30, 0),
            end_date=datetime(2024, 6, 15, 10, 30, 0),
        )
        assert record.type == "HKQuantityTypeIdentifierHeartRate"
        assert record.source_name == "Apple Watch"
        assert record.element_type == "Record"
        assert record.date_for_filtering == datetime(2024, 6, 15, 10, 30, 0)

    def test_initialization_complete_fields(self) -> None:
        """Test HealthRecord with all optional fields."""
        metadata = [MetadataEntry(key="key1", value="value1")]
        hrv_metadata = [{"bpm": "72", "time": "10:30:00"}]

        record = HealthRecord(
            type="HKQuantityTypeIdentifierHeartRate",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 15, 10, 30, 0),
            end_date=datetime(2024, 6, 15, 10, 30, 0),
            source_version="10.0",
            device="Device Info",
            unit="count/min",
            value="72",
            creation_date=datetime(2024, 6, 15, 10, 30, 5),
            metadata=metadata,
            hrv_metadata=hrv_metadata,
        )
        assert record.source_version == "10.0"
        assert record.device == "Device Info"
        assert record.unit == "count/min"
        assert record.value == "72"
        assert record.creation_date == datetime(2024, 6, 15, 10, 30, 5)
        assert record.metadata == metadata
        assert record.hrv_metadata == hrv_metadata

    def test_to_dict_camelcase_conversion(self) -> None:
        """Test that to_dict converts snake_case to camelCase."""
        record = HealthRecord(
            type="HKQuantityTypeIdentifierHeartRate",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 15, 10, 30, 0),
            end_date=datetime(2024, 6, 15, 10, 30, 0),
            source_version="10.0",
        )
        result = record.to_dict()
        assert "sourceName" in result
        assert "startDate" in result
        assert "endDate" in result
        assert "sourceVersion" in result
        assert "source_name" not in result
        assert "start_date" not in result

    def test_to_dict_excludes_none_values(self) -> None:
        """Test that to_dict excludes None optional fields."""
        record = HealthRecord(
            type="HKQuantityTypeIdentifierHeartRate",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 15, 10, 30, 0),
            end_date=datetime(2024, 6, 15, 10, 30, 0),
        )
        result = record.to_dict()
        assert "value" not in result
        assert "unit" not in result
        assert "device" not in result
        assert "sourceVersion" not in result
        assert "creationDate" not in result
        assert "metadata" not in result
        assert "hrvMetadata" not in result

    def test_nested_metadata_serialization(self) -> None:
        """Test that metadata list is properly serialized."""
        metadata = [
            MetadataEntry(key="key1", value="value1"),
            MetadataEntry(key="key2", value="value2"),
        ]
        record = HealthRecord(
            type="HKQuantityTypeIdentifierHeartRate",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 15, 10, 30, 0),
            end_date=datetime(2024, 6, 15, 10, 30, 0),
            metadata=metadata,
        )
        result = record.to_dict()
        assert "metadata" in result
        assert len(result["metadata"]) == 2
        assert result["metadata"][0] == {"key": "key1", "value": "value1"}
        assert result["metadata"][1] == {"key": "key2", "value": "value2"}

    def test_hrv_metadata_serialization(self) -> None:
        """Test that HRV metadata is properly serialized."""
        hrv_metadata = [{"bpm": "72", "time": "10:30:00"}, {"bpm": "73", "time": "10:30:01"}]
        record = HealthRecord(
            type="HKQuantityTypeIdentifierHeartRate",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 15, 10, 30, 0),
            end_date=datetime(2024, 6, 15, 10, 30, 0),
            hrv_metadata=hrv_metadata,
        )
        result = record.to_dict()
        assert "hrvMetadata" in result
        assert result["hrvMetadata"] == hrv_metadata

    def test_empty_metadata_lists_excluded(self) -> None:
        """Test that empty metadata lists are not included in output."""
        record = HealthRecord(
            type="HKQuantityTypeIdentifierHeartRate",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 15, 10, 30, 0),
            end_date=datetime(2024, 6, 15, 10, 30, 0),
            metadata=[],
            hrv_metadata=[],
        )
        result = record.to_dict()
        assert "metadata" not in result
        assert "hrvMetadata" not in result


class TestWorkoutStatistics:
    """Tests for WorkoutStatistics dataclass."""

    def test_initialization(self) -> None:
        """Test WorkoutStatistics initialization."""
        stats = WorkoutStatistics(
            type="HKQuantityTypeIdentifierHeartRate",
            start_date=datetime(2024, 6, 15, 6, 0, 0),
            end_date=datetime(2024, 6, 15, 6, 45, 30),
            average="145",
            minimum="120",
            maximum="165",
            sum="6555",
            unit="count/min",
        )
        assert stats.type == "HKQuantityTypeIdentifierHeartRate"
        assert stats.average == "145"
        assert stats.unit == "count/min"

    def test_to_dict_with_all_fields(self) -> None:
        """Test WorkoutStatistics to_dict with all fields."""
        stats = WorkoutStatistics(
            type="HKQuantityTypeIdentifierHeartRate",
            start_date=datetime(2024, 6, 15, 6, 0, 0),
            end_date=datetime(2024, 6, 15, 6, 45, 30),
            average="145",
            minimum="120",
            maximum="165",
            sum="6555",
            unit="count/min",
        )
        result = stats.to_dict()
        assert result["type"] == "HKQuantityTypeIdentifierHeartRate"
        assert result["average"] == "145"
        assert result["minimum"] == "120"
        assert result["maximum"] == "165"
        assert result["sum"] == "6555"
        assert result["unit"] == "count/min"

    def test_to_dict_excludes_none_values(self) -> None:
        """Test WorkoutStatistics to_dict excludes None values."""
        stats = WorkoutStatistics(
            type="HKQuantityTypeIdentifierHeartRate",
            start_date=datetime(2024, 6, 15, 6, 0, 0),
            end_date=datetime(2024, 6, 15, 6, 45, 30),
        )
        result = stats.to_dict()
        assert "average" not in result
        assert "minimum" not in result
        assert "maximum" not in result
        assert "sum" not in result
        assert "unit" not in result


class TestWorkoutEvent:
    """Tests for WorkoutEvent dataclass."""

    def test_initialization(self) -> None:
        """Test WorkoutEvent initialization."""
        event = WorkoutEvent(
            type="HKWorkoutEventTypePause",
            date=datetime(2024, 6, 15, 6, 15, 0),
            duration="2",
            duration_unit="min",
        )
        assert event.type == "HKWorkoutEventTypePause"
        assert event.date == datetime(2024, 6, 15, 6, 15, 0)
        assert event.duration == "2"
        assert event.duration_unit == "min"

    def test_to_dict_with_duration(self) -> None:
        """Test WorkoutEvent to_dict with duration."""
        event = WorkoutEvent(
            type="HKWorkoutEventTypePause",
            date=datetime(2024, 6, 15, 6, 15, 0),
            duration="2",
            duration_unit="min",
        )
        result = event.to_dict()
        assert result["type"] == "HKWorkoutEventTypePause"
        assert "duration" in result
        assert result["duration"] == "2"
        assert result["durationUnit"] == "min"

    def test_to_dict_without_duration(self) -> None:
        """Test WorkoutEvent to_dict without duration."""
        event = WorkoutEvent(
            type="HKWorkoutEventTypeResume",
            date=datetime(2024, 6, 15, 6, 17, 0),
        )
        result = event.to_dict()
        assert result["type"] == "HKWorkoutEventTypeResume"
        assert "duration" not in result
        assert "durationUnit" not in result


class TestWorkout:
    """Tests for Workout dataclass."""

    def test_initialization_minimal(self) -> None:
        """Test Workout with minimal required fields."""
        workout = Workout(
            workout_activity_type="HKWorkoutActivityTypeRunning",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 15, 6, 0, 0),
            end_date=datetime(2024, 6, 15, 6, 45, 30),
        )
        assert workout.workout_activity_type == "HKWorkoutActivityTypeRunning"
        assert workout.source_name == "Apple Watch"
        assert workout.element_type == "Workout"
        assert workout.date_for_filtering == datetime(2024, 6, 15, 6, 0, 0)

    def test_to_dict_with_statistics(self) -> None:
        """Test Workout to_dict with statistics."""
        stats = [
            WorkoutStatistics(
                type="HKQuantityTypeIdentifierHeartRate",
                start_date=datetime(2024, 6, 15, 6, 0, 0),
                end_date=datetime(2024, 6, 15, 6, 45, 30),
                average="145",
                unit="count/min",
            )
        ]
        workout = Workout(
            workout_activity_type="HKWorkoutActivityTypeRunning",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 15, 6, 0, 0),
            end_date=datetime(2024, 6, 15, 6, 45, 30),
            statistics=stats,
        )
        result = workout.to_dict()
        assert "statistics" in result
        assert len(result["statistics"]) == 1
        assert result["statistics"][0]["type"] == "HKQuantityTypeIdentifierHeartRate"

    def test_to_dict_with_events(self) -> None:
        """Test Workout to_dict with events."""
        events = [
            WorkoutEvent(
                type="HKWorkoutEventTypePause",
                date=datetime(2024, 6, 15, 6, 15, 0),
                duration="2",
                duration_unit="min",
            )
        ]
        workout = Workout(
            workout_activity_type="HKWorkoutActivityTypeRunning",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 15, 6, 0, 0),
            end_date=datetime(2024, 6, 15, 6, 45, 30),
            events=events,
        )
        result = workout.to_dict()
        assert "events" in result
        assert len(result["events"]) == 1
        assert result["events"][0]["type"] == "HKWorkoutEventTypePause"

    def test_optional_fields_excluded(self) -> None:
        """Test that optional fields are excluded from to_dict."""
        workout = Workout(
            workout_activity_type="HKWorkoutActivityTypeRunning",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 15, 6, 0, 0),
            end_date=datetime(2024, 6, 15, 6, 45, 30),
        )
        result = workout.to_dict()
        assert "duration" not in result
        assert "totalDistance" not in result
        assert "totalEnergyBurned" not in result
        assert "metadata" not in result
        assert "statistics" not in result
        assert "events" not in result


class TestActivitySummary:
    """Tests for ActivitySummary dataclass."""

    def test_date_components_parsing(self) -> None:
        """Test that date_components string is parsed to datetime."""
        summary = ActivitySummary(
            date_components="2024-06-15",
            active_energy_burned="550.5",
            active_energy_burned_goal="500",
        )
        assert summary.element_type == "ActivitySummary"
        assert summary.date_for_filtering == datetime(2024, 6, 15, 0, 0, 0)

    def test_post_init_date_conversion(self) -> None:
        """Test __post_init__ sets date_for_filtering correctly."""
        summary = ActivitySummary(
            date_components="2024-06-15",
            active_energy_burned="550.5",
        )
        assert isinstance(summary.date_for_filtering, datetime)
        assert summary.date_for_filtering.year == 2024
        assert summary.date_for_filtering.month == 6
        assert summary.date_for_filtering.day == 15

    def test_post_init_invalid_date(self) -> None:
        """Test __post_init__ handles invalid date gracefully."""
        summary = ActivitySummary(
            date_components="invalid-date",
            active_energy_burned="550.5",
        )
        assert summary.date_for_filtering is None

    def test_to_dict_format(self) -> None:
        """Test ActivitySummary to_dict format."""
        summary = ActivitySummary(
            date_components="2024-06-15",
            active_energy_burned="550.5",
            active_energy_burned_goal="500",
            active_energy_burned_unit="kcal",
            apple_move_time="60",
            apple_move_time_goal="50",
        )
        result = summary.to_dict()
        assert result["dateComponents"] == "2024-06-15"
        assert result["activeEnergyBurned"] == "550.5"
        assert result["activeEnergyBurnedGoal"] == "500"
        assert result["activeEnergyBurnedUnit"] == "kcal"
        assert result["appleMoveTime"] == "60"
        assert result["appleMoveTimeGoal"] == "50"

    def test_to_dict_excludes_none_values(self) -> None:
        """Test ActivitySummary to_dict excludes None values."""
        summary = ActivitySummary(
            date_components="2024-06-15",
            active_energy_burned="550.5",
        )
        result = summary.to_dict()
        assert "activeEnergyBurnedGoal" not in result
        assert "appleMoveTime" not in result
        assert "appleExerciseTime" not in result


class TestAudiogram:
    """Tests for Audiogram dataclass."""

    def test_initialization(self) -> None:
        """Test Audiogram initialization."""
        audiogram = Audiogram(
            type="Audiogram",
            source_name="Health App",
            start_date=datetime(2024, 5, 10, 14, 0, 0),
            end_date=datetime(2024, 5, 10, 14, 30, 0),
        )
        assert audiogram.type == "Audiogram"
        assert audiogram.source_name == "Health App"
        assert audiogram.element_type == "Audiogram"
        assert audiogram.date_for_filtering == datetime(2024, 5, 10, 14, 0, 0)

    def test_sensitivity_points_serialization(self) -> None:
        """Test that sensitivity_points are properly serialized."""
        sensitivity_points = [
            {"frequency": "1000", "leftEarSensitivity": "20", "rightEarSensitivity": "25"},
            {"frequency": "4000", "leftEarSensitivity": "30", "rightEarSensitivity": "35"},
        ]
        audiogram = Audiogram(
            type="Audiogram",
            source_name="Health App",
            start_date=datetime(2024, 5, 10, 14, 0, 0),
            end_date=datetime(2024, 5, 10, 14, 30, 0),
            sensitivity_points=sensitivity_points,
        )
        result = audiogram.to_dict()
        assert "sensitivityPoints" in result
        assert len(result["sensitivityPoints"]) == 2
        assert result["sensitivityPoints"][0]["frequency"] == "1000"

    def test_to_dict_with_metadata(self) -> None:
        """Test Audiogram to_dict with metadata."""
        metadata = [MetadataEntry(key="HKMetadataKeyAudiogramType", value="diagnostic")]
        audiogram = Audiogram(
            type="Audiogram",
            source_name="Health App",
            start_date=datetime(2024, 5, 10, 14, 0, 0),
            end_date=datetime(2024, 5, 10, 14, 30, 0),
            metadata=metadata,
        )
        result = audiogram.to_dict()
        assert "metadata" in result
        assert len(result["metadata"]) == 1
        assert result["metadata"][0]["key"] == "HKMetadataKeyAudiogramType"

    def test_to_dict_excludes_none_values(self) -> None:
        """Test Audiogram to_dict excludes None values."""
        audiogram = Audiogram(
            type="Audiogram",
            source_name="Health App",
            start_date=datetime(2024, 5, 10, 14, 0, 0),
            end_date=datetime(2024, 5, 10, 14, 30, 0),
        )
        result = audiogram.to_dict()
        assert "sourceVersion" not in result
        assert "device" not in result
        assert "creationDate" not in result
        assert "sensitivityPoints" not in result
        assert "metadata" not in result
