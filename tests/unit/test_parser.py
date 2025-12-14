"""Unit tests for XML parser."""

from datetime import datetime
from pathlib import Path

from lxml import etree

from src.parser import HealthDataParser


class TestHealthDataParser:
    """Tests for HealthDataParser class."""

    def test_initialization(self) -> None:
        """Test parser initialization with file path."""
        parser = HealthDataParser("/path/to/file.xml")
        assert parser.xml_file_path == "/path/to/file.xml"

    def test_parse_date_valid_format(self) -> None:
        """Test parsing valid date string."""
        parser = HealthDataParser("")
        result = parser.parse_date("2024-06-15 10:30:00 -0600")
        assert isinstance(result, datetime)
        assert result.year == 2024
        assert result.month == 6
        assert result.day == 15
        assert result.hour == 10
        assert result.minute == 30

    def test_parse_date_with_timezone(self) -> None:
        """Test parsing date string with timezone."""
        parser = HealthDataParser("")
        result = parser.parse_date("2024-06-15 16:14:39 -0600")
        assert isinstance(result, datetime)
        assert result.year == 2024

    def test_parse_date_none_input(self) -> None:
        """Test parsing None returns None."""
        parser = HealthDataParser("")
        result = parser.parse_date(None)
        assert result is None

    def test_parse_date_empty_string(self) -> None:
        """Test parsing empty string returns None."""
        parser = HealthDataParser("")
        result = parser.parse_date("")
        assert result is None

    def test_parse_date_invalid_returns_none(self) -> None:
        """Test parsing invalid date string returns None."""
        parser = HealthDataParser("")
        result = parser.parse_date("not a date")
        assert result is None

    def test_parse_record_minimal_attributes(self) -> None:
        """Test parsing Record with minimal attributes."""
        parser = HealthDataParser("")
        xml_string = """
        <Record type="HKQuantityTypeIdentifierHeartRate"
                sourceName="Apple Watch"
                startDate="2024-06-15 10:30:00 -0600"
                endDate="2024-06-15 10:30:00 -0600"/>
        """
        elem = etree.fromstring(xml_string)
        record = parser.parse_record(elem)

        assert record.type == "HKQuantityTypeIdentifierHeartRate"
        assert record.source_name == "Apple Watch"
        assert record.start_date.year == 2024
        assert record.end_date.year == 2024
        assert record.value is None
        assert record.unit is None
        assert len(record.metadata) == 0

    def test_parse_record_complete_attributes(self) -> None:
        """Test parsing Record with all attributes."""
        parser = HealthDataParser("")
        xml_string = """
        <Record type="HKQuantityTypeIdentifierHeartRate"
                sourceName="Apple Watch"
                sourceVersion="10.0"
                device="Device Info"
                unit="count/min"
                value="72"
                creationDate="2024-06-15 10:30:05 -0600"
                startDate="2024-06-15 10:30:00 -0600"
                endDate="2024-06-15 10:30:00 -0600"/>
        """
        elem = etree.fromstring(xml_string)
        record = parser.parse_record(elem)

        assert record.type == "HKQuantityTypeIdentifierHeartRate"
        assert record.source_version == "10.0"
        assert record.device == "Device Info"
        assert record.unit == "count/min"
        assert record.value == "72"
        assert record.creation_date.year == 2024

    def test_parse_record_with_metadata(self) -> None:
        """Test parsing Record with metadata entries."""
        parser = HealthDataParser("")
        xml_string = """
        <Record type="HKQuantityTypeIdentifierHeartRate"
                sourceName="Apple Watch"
                startDate="2024-06-15 10:30:00 -0600"
                endDate="2024-06-15 10:30:00 -0600">
            <MetadataEntry key="key1" value="value1"/>
            <MetadataEntry key="key2" value="value2"/>
        </Record>
        """
        elem = etree.fromstring(xml_string)
        record = parser.parse_record(elem)

        assert len(record.metadata) == 2
        assert record.metadata[0].key == "key1"
        assert record.metadata[0].value == "value1"
        assert record.metadata[1].key == "key2"
        assert record.metadata[1].value == "value2"

    def test_parse_record_with_hrv_metadata(self) -> None:
        """Test parsing Record with HRV metadata."""
        parser = HealthDataParser("")
        xml_string = """
        <Record type="HKQuantityTypeIdentifierHeartRateVariabilitySDNN"
                sourceName="Apple Watch"
                startDate="2024-06-15 10:55:00 -0600"
                endDate="2024-06-15 10:55:00 -0600">
            <HeartRateVariabilityMetadataList>
                <InstantaneousBeatsPerMinute bpm="68" time="10:55:00.123"/>
                <InstantaneousBeatsPerMinute bpm="70" time="10:55:01.234"/>
            </HeartRateVariabilityMetadataList>
        </Record>
        """
        elem = etree.fromstring(xml_string)
        record = parser.parse_record(elem)

        assert len(record.hrv_metadata) == 2
        assert record.hrv_metadata[0]["bpm"] == "68"
        assert record.hrv_metadata[0]["time"] == "10:55:00.123"
        assert record.hrv_metadata[1]["bpm"] == "70"

    def test_parse_workout_minimal(self) -> None:
        """Test parsing Workout with minimal attributes."""
        parser = HealthDataParser("")
        xml_string = """
        <Workout workoutActivityType="HKWorkoutActivityTypeRunning"
                 sourceName="Apple Watch"
                 startDate="2024-06-15 06:00:00 -0600"
                 endDate="2024-06-15 06:45:30 -0600"/>
        """
        elem = etree.fromstring(xml_string)
        workout = parser.parse_workout(elem)

        assert workout.workout_activity_type == "HKWorkoutActivityTypeRunning"
        assert workout.source_name == "Apple Watch"
        assert workout.start_date.year == 2024
        assert workout.duration is None
        assert len(workout.statistics) == 0
        assert len(workout.events) == 0

    def test_parse_workout_with_statistics(self) -> None:
        """Test parsing Workout with statistics."""
        parser = HealthDataParser("")
        xml_string = """
        <Workout workoutActivityType="HKWorkoutActivityTypeRunning"
                 sourceName="Apple Watch"
                 startDate="2024-06-15 06:00:00 -0600"
                 endDate="2024-06-15 06:45:30 -0600">
            <WorkoutStatistics type="HKQuantityTypeIdentifierHeartRate"
                              startDate="2024-06-15 06:00:00 -0600"
                              endDate="2024-06-15 06:45:30 -0600"
                              average="145"
                              minimum="120"
                              maximum="165"
                              sum="6555"
                              unit="count/min"/>
        </Workout>
        """
        elem = etree.fromstring(xml_string)
        workout = parser.parse_workout(elem)

        assert len(workout.statistics) == 1
        assert workout.statistics[0].type == "HKQuantityTypeIdentifierHeartRate"
        assert workout.statistics[0].average == "145"
        assert workout.statistics[0].unit == "count/min"

    def test_parse_workout_with_events(self) -> None:
        """Test parsing Workout with events."""
        parser = HealthDataParser("")
        xml_string = """
        <Workout workoutActivityType="HKWorkoutActivityTypeRunning"
                 sourceName="Apple Watch"
                 startDate="2024-06-15 06:00:00 -0600"
                 endDate="2024-06-15 06:45:30 -0600">
            <WorkoutEvent type="HKWorkoutEventTypePause"
                         date="2024-06-15 06:15:00 -0600"
                         duration="2"
                         durationUnit="min"/>
            <WorkoutEvent type="HKWorkoutEventTypeResume"
                         date="2024-06-15 06:17:00 -0600"/>
        </Workout>
        """
        elem = etree.fromstring(xml_string)
        workout = parser.parse_workout(elem)

        assert len(workout.events) == 2
        assert workout.events[0].type == "HKWorkoutEventTypePause"
        assert workout.events[0].duration == "2"
        assert workout.events[1].type == "HKWorkoutEventTypeResume"
        assert workout.events[1].duration is None

    def test_parse_workout_with_metadata(self) -> None:
        """Test parsing Workout with metadata."""
        parser = HealthDataParser("")
        xml_string = """
        <Workout workoutActivityType="HKWorkoutActivityTypeRunning"
                 sourceName="Apple Watch"
                 startDate="2024-06-15 06:00:00 -0600"
                 endDate="2024-06-15 06:45:30 -0600">
            <MetadataEntry key="HKMetadataKeyIndoorWorkout" value="0"/>
        </Workout>
        """
        elem = etree.fromstring(xml_string)
        workout = parser.parse_workout(elem)

        assert len(workout.metadata) == 1
        assert workout.metadata[0].key == "HKMetadataKeyIndoorWorkout"
        assert workout.metadata[0].value == "0"

    def test_parse_activity_summary(self) -> None:
        """Test parsing ActivitySummary."""
        parser = HealthDataParser("")
        xml_string = """
        <ActivitySummary dateComponents="2024-06-15"
                         activeEnergyBurned="550.5"
                         activeEnergyBurnedGoal="500"
                         activeEnergyBurnedUnit="kcal"
                         appleMoveTime="60"
                         appleMoveTimeGoal="50"
                         appleExerciseTime="45"
                         appleExerciseTimeGoal="30"
                         appleStandHours="12"
                         appleStandHoursGoal="12"/>
        """
        elem = etree.fromstring(xml_string)
        summary = parser.parse_activity_summary(elem)

        assert summary.date_components == "2024-06-15"
        assert summary.active_energy_burned == "550.5"
        assert summary.active_energy_burned_goal == "500"
        assert summary.apple_move_time == "60"

    def test_parse_audiogram_with_sensitivity_points(self) -> None:
        """Test parsing Audiogram with sensitivity points."""
        parser = HealthDataParser("")
        xml_string = """
        <Audiogram type="Audiogram"
                   sourceName="Health App"
                   startDate="2024-05-10 14:00:00 -0600"
                   endDate="2024-05-10 14:30:00 -0600">
            <SensitivityPoint frequencyValue="1000" frequencyUnit="Hz"
                             leftEarValue="20" rightEarValue="25"/>
            <SensitivityPoint frequencyValue="4000" frequencyUnit="Hz"
                             leftEarValue="30" rightEarValue="35"/>
        </Audiogram>
        """
        elem = etree.fromstring(xml_string)
        audiogram = parser.parse_audiogram(elem)

        assert audiogram.type == "Audiogram"
        assert audiogram.source_name == "Health App"
        assert len(audiogram.sensitivity_points) == 2
        assert audiogram.sensitivity_points[0]["frequencyValue"] == "1000"
        assert audiogram.sensitivity_points[0]["leftEarValue"] == "20"

    def test_parse_audiogram_with_metadata(self) -> None:
        """Test parsing Audiogram with metadata."""
        parser = HealthDataParser("")
        xml_string = """
        <Audiogram type="Audiogram"
                   sourceName="Health App"
                   startDate="2024-05-10 14:00:00 -0600"
                   endDate="2024-05-10 14:30:00 -0600">
            <MetadataEntry key="HKMetadataKeyAudiogramType" value="diagnostic"/>
        </Audiogram>
        """
        elem = etree.fromstring(xml_string)
        audiogram = parser.parse_audiogram(elem)

        assert len(audiogram.metadata) == 1
        assert audiogram.metadata[0].key == "HKMetadataKeyAudiogramType"

    def test_stream_elements_yields_all_types(self, temp_xml_file: Path) -> None:
        """Test that stream_elements yields all element types."""
        xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<HealthData>
    <Record type="HKQuantityTypeIdentifierHeartRate"
            sourceName="Apple Watch"
            startDate="2024-06-15 10:30:00 -0600"
            endDate="2024-06-15 10:30:00 -0600"/>
    <Workout workoutActivityType="HKWorkoutActivityTypeRunning"
             sourceName="Apple Watch"
             startDate="2024-06-15 06:00:00 -0600"
             endDate="2024-06-15 06:45:30 -0600"/>
    <ActivitySummary dateComponents="2024-06-15"
                     activeEnergyBurned="550.5"/>
    <Audiogram type="Audiogram"
               sourceName="Health App"
               startDate="2024-05-10 14:00:00 -0600"
               endDate="2024-05-10 14:30:00 -0600"/>
</HealthData>
"""
        temp_xml_file.write_text(xml_content)
        parser = HealthDataParser(str(temp_xml_file))

        elements = list(parser.stream_elements())

        assert len(elements) == 4
        assert elements[0].element_type == "Record"
        assert elements[1].element_type == "Workout"
        assert elements[2].element_type == "ActivitySummary"
        assert elements[3].element_type == "Audiogram"

    def test_stream_elements_with_empty_file(self, temp_xml_file: Path) -> None:
        """Test stream_elements with empty XML file."""
        xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<HealthData>
</HealthData>
"""
        temp_xml_file.write_text(xml_content)
        parser = HealthDataParser(str(temp_xml_file))

        elements = list(parser.stream_elements())

        assert len(elements) == 0

    def test_stream_elements_handles_malformed_element(self, temp_xml_file: Path, caplog) -> None:
        """Test that stream_elements continues on malformed elements."""
        xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<HealthData>
    <Record type="HKQuantityTypeIdentifierHeartRate"
            sourceName="Apple Watch"
            startDate="2024-06-15 10:30:00 -0600"
            endDate="2024-06-15 10:30:00 -0600"/>
    <Record type="BadRecord"
            startDate="not-a-date"
            endDate="also-not-a-date"/>
    <Record type="HKQuantityTypeIdentifierStepCount"
            sourceName="iPhone"
            startDate="2024-06-15 11:00:00 -0600"
            endDate="2024-06-15 11:00:00 -0600"/>
</HealthData>
"""
        temp_xml_file.write_text(xml_content)
        parser = HealthDataParser(str(temp_xml_file))

        elements = list(parser.stream_elements())

        # Should get 3 elements even though one has bad dates
        # (parser doesn't fail on bad dates, just returns None)
        assert len(elements) == 3
