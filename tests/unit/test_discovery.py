"""Unit tests for type discovery."""

from pathlib import Path

from src.discovery import TypeDiscovery


class TestTypeDiscovery:
    """Tests for TypeDiscovery class."""

    def test_initialization(self) -> None:
        """Test TypeDiscovery initialization."""
        discovery = TypeDiscovery("/path/to/file.xml")
        assert discovery.xml_file_path == "/path/to/file.xml"

    def test_discover_types_all_categories(self, sample_complete_export: Path) -> None:
        """Test discovering all four element types."""
        discovery = TypeDiscovery(str(sample_complete_export))
        result = discovery.discover_types()

        assert "Record" in result
        assert "Workout" in result
        assert "ActivitySummary" in result
        assert "Audiogram" in result

    def test_discover_types_deduplication(self, temp_xml_file: Path) -> None:
        """Test that duplicate types are deduplicated."""
        xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<HealthData>
    <Record type="HKQuantityTypeIdentifierHeartRate"
            sourceName="Apple Watch"
            startDate="2024-06-15 10:30:00 -0600"
            endDate="2024-06-15 10:30:00 -0600"/>
    <Record type="HKQuantityTypeIdentifierHeartRate"
            sourceName="Apple Watch"
            startDate="2024-06-15 10:31:00 -0600"
            endDate="2024-06-15 10:31:00 -0600"/>
    <Record type="HKQuantityTypeIdentifierStepCount"
            sourceName="iPhone"
            startDate="2024-06-15 11:00:00 -0600"
            endDate="2024-06-15 11:00:00 -0600"/>
</HealthData>
"""
        temp_xml_file.write_text(xml_content)
        discovery = TypeDiscovery(str(temp_xml_file))
        result = discovery.discover_types()

        assert len(result["Record"]) == 2  # Only unique types
        assert "HKQuantityTypeIdentifierHeartRate" in result["Record"]
        assert "HKQuantityTypeIdentifierStepCount" in result["Record"]

    def test_discover_types_sorted_output(self, temp_xml_file: Path) -> None:
        """Test that discovered types are sorted alphabetically."""
        xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<HealthData>
    <Record type="HKQuantityTypeIdentifierStepCount"
            sourceName="iPhone"
            startDate="2024-06-15 11:00:00 -0600"
            endDate="2024-06-15 11:00:00 -0600"/>
    <Record type="HKQuantityTypeIdentifierHeartRate"
            sourceName="Apple Watch"
            startDate="2024-06-15 10:30:00 -0600"
            endDate="2024-06-15 10:30:00 -0600"/>
    <Record type="HKQuantityTypeIdentifierActiveEnergyBurned"
            sourceName="Apple Watch"
            startDate="2024-06-15 12:00:00 -0600"
            endDate="2024-06-15 12:00:00 -0600"/>
</HealthData>
"""
        temp_xml_file.write_text(xml_content)
        discovery = TypeDiscovery(str(temp_xml_file))
        result = discovery.discover_types()

        # Should be sorted alphabetically
        expected = [
            "HKQuantityTypeIdentifierActiveEnergyBurned",
            "HKQuantityTypeIdentifierHeartRate",
            "HKQuantityTypeIdentifierStepCount",
        ]
        assert result["Record"] == expected

    def test_discover_types_empty_xml(self, temp_xml_file: Path) -> None:
        """Test discovering types from empty XML file."""
        xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<HealthData>
</HealthData>
"""
        temp_xml_file.write_text(xml_content)
        discovery = TypeDiscovery(str(temp_xml_file))
        result = discovery.discover_types()

        assert result == {}

    def test_discover_types_returns_correct_structure(self, sample_complete_export: Path) -> None:
        """Test that discover_types returns correct dict structure."""
        discovery = TypeDiscovery(str(sample_complete_export))
        result = discovery.discover_types()

        # Verify result is a dict with string keys and list values
        assert isinstance(result, dict)
        for key, value in result.items():
            assert isinstance(key, str)
            assert isinstance(value, list)
            # All values in lists should be strings
            for item in value:
                assert isinstance(item, str)

    def test_discover_types_workout_types(self, temp_xml_file: Path) -> None:
        """Test discovering workout activity types."""
        xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<HealthData>
    <Workout workoutActivityType="HKWorkoutActivityTypeRunning"
             sourceName="Apple Watch"
             startDate="2024-06-15 06:00:00 -0600"
             endDate="2024-06-15 06:45:30 -0600"/>
    <Workout workoutActivityType="HKWorkoutActivityTypeCycling"
             sourceName="Apple Watch"
             startDate="2024-06-14 16:00:00 -0600"
             endDate="2024-06-14 16:30:00 -0600"/>
</HealthData>
"""
        temp_xml_file.write_text(xml_content)
        discovery = TypeDiscovery(str(temp_xml_file))
        result = discovery.discover_types()

        assert "Workout" in result
        assert "HKWorkoutActivityTypeRunning" in result["Workout"]
        assert "HKWorkoutActivityTypeCycling" in result["Workout"]

    def test_discover_types_activity_summary_and_audiogram(self, temp_xml_file: Path) -> None:
        """Test discovering ActivitySummary and Audiogram types."""
        xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<HealthData>
    <ActivitySummary dateComponents="2024-06-15"
                     activeEnergyBurned="550.5"/>
    <ActivitySummary dateComponents="2024-06-14"
                     activeEnergyBurned="350.2"/>
    <Audiogram type="Audiogram"
               sourceName="Health App"
               startDate="2024-05-10 14:00:00 -0600"
               endDate="2024-05-10 14:30:00 -0600"/>
</HealthData>
"""
        temp_xml_file.write_text(xml_content)
        discovery = TypeDiscovery(str(temp_xml_file))
        result = discovery.discover_types()

        # ActivitySummary and Audiogram should have single entry each
        assert result["ActivitySummary"] == ["ActivitySummary"]
        assert result["Audiogram"] == ["Audiogram"]
