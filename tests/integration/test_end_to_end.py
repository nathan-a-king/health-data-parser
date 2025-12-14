"""Integration tests for end-to-end workflows."""

import json
from datetime import datetime
from pathlib import Path

from src.discovery import TypeDiscovery
from src.exporter import JSONExporter
from src.filters import HealthDataFilter
from src.parser import HealthDataParser


class TestEndToEnd:
    """Integration tests for complete workflows."""

    def test_complete_workflow_parse_filter_export(
        self, sample_complete_export: Path, temp_output_file: Path
    ) -> None:
        """Test complete workflow: parse → filter → export."""
        # Parse all elements
        parser = HealthDataParser(str(sample_complete_export))
        all_elements = list(parser.stream_elements())

        # Filter elements (no filters, should include all)
        filter_obj = HealthDataFilter()
        filtered_elements = [elem for elem in all_elements if filter_obj.should_include(elem)]

        # Export to JSON
        exporter = JSONExporter(str(temp_output_file))
        count = exporter.export(filtered_elements)

        # Verify results
        assert count > 0
        assert temp_output_file.exists()

        # Verify JSON is valid and contains expected elements
        content = temp_output_file.read_text()
        data = json.loads(content)
        assert isinstance(data, list)
        assert len(data) == count

    def test_workflow_with_date_filter(
        self, sample_complete_export: Path, temp_output_file: Path
    ) -> None:
        """Test workflow with date range filtering."""
        # Parse all elements
        parser = HealthDataParser(str(sample_complete_export))
        all_elements = list(parser.stream_elements())

        # Filter by date range
        filter_obj = HealthDataFilter(
            start_date=datetime(2024, 6, 14), end_date=datetime(2024, 6, 15)
        )
        filtered_elements = [elem for elem in all_elements if filter_obj.should_include(elem)]

        # Export to JSON
        exporter = JSONExporter(str(temp_output_file))
        count = exporter.export(filtered_elements)

        # Verify filtering worked
        assert count > 0
        content = temp_output_file.read_text()
        data = json.loads(content)

        # Verify all dates fall within range
        for item in data:
            if "startDate" in item:
                start_date = datetime.fromisoformat(item["startDate"])
                # Compare dates only, ignoring time and timezone
                assert (
                    datetime(2024, 6, 14).date()
                    <= start_date.date()
                    <= datetime(2024, 6, 16).date()
                )

    def test_workflow_with_type_filter(
        self, sample_complete_export: Path, temp_output_file: Path
    ) -> None:
        """Test workflow with type filtering."""
        # Parse all elements
        parser = HealthDataParser(str(sample_complete_export))
        all_elements = list(parser.stream_elements())

        # Filter to only Record types
        filter_obj = HealthDataFilter(
            selected_types={
                ("Record", "HKQuantityTypeIdentifierHeartRate"),
                ("Record", "HKQuantityTypeIdentifierStepCount"),
            }
        )
        filtered_elements = [elem for elem in all_elements if filter_obj.should_include(elem)]

        # Export to JSON
        exporter = JSONExporter(str(temp_output_file))
        count = exporter.export(filtered_elements)

        # Verify only Records were exported
        content = temp_output_file.read_text()
        data = json.loads(content)

        for item in data:
            assert "type" in item  # All should be Records
            assert item["type"] in [
                "HKQuantityTypeIdentifierHeartRate",
                "HKQuantityTypeIdentifierStepCount",
            ]
            # Should not have workout-specific or activity summary fields
            assert "workoutActivityType" not in item
            assert "dateComponents" not in item

    def test_workflow_discovery_integration(self, sample_complete_export: Path) -> None:
        """Test type discovery integration."""
        # Discover types
        discovery = TypeDiscovery(str(sample_complete_export))
        types_dict = discovery.discover_types()

        # Verify all element types were discovered
        assert "Record" in types_dict
        assert "Workout" in types_dict
        assert "ActivitySummary" in types_dict

        # Verify types are sorted
        for type_list in types_dict.values():
            assert type_list == sorted(type_list)

        # Parse and verify discovered types match
        parser = HealthDataParser(str(sample_complete_export))
        all_elements = list(parser.stream_elements())

        # Collect actual types from parsed elements
        actual_record_types = set()
        actual_workout_types = set()

        for elem in all_elements:
            if elem.element_type == "Record":
                actual_record_types.add(elem.type)
            elif elem.element_type == "Workout":
                actual_workout_types.add(elem.workout_activity_type)

        # Verify discovered types match actual types
        assert set(types_dict.get("Record", [])) == actual_record_types
        assert set(types_dict.get("Workout", [])) == actual_workout_types

    def test_workflow_no_matches_returns_empty(
        self, sample_complete_export: Path, temp_output_file: Path
    ) -> None:
        """Test that workflow with no matching elements exports empty array."""
        # Parse all elements
        parser = HealthDataParser(str(sample_complete_export))
        all_elements = list(parser.stream_elements())

        # Filter to date range with no elements
        filter_obj = HealthDataFilter(
            start_date=datetime(2030, 1, 1), end_date=datetime(2030, 12, 31)
        )
        filtered_elements = [elem for elem in all_elements if filter_obj.should_include(elem)]

        # Export to JSON
        exporter = JSONExporter(str(temp_output_file))
        count = exporter.export(filtered_elements)

        # Verify no elements exported
        assert count == 0
        content = temp_output_file.read_text()
        data = json.loads(content)
        assert data == []

    def test_output_json_structure_valid(
        self, sample_complete_export: Path, temp_output_file: Path
    ) -> None:
        """Test that output JSON has valid structure."""
        # Parse and export all elements
        parser = HealthDataParser(str(sample_complete_export))
        all_elements = list(parser.stream_elements())
        exporter = JSONExporter(str(temp_output_file))
        exporter.export(all_elements)

        # Load and verify JSON structure
        content = temp_output_file.read_text()
        data = json.loads(content)

        assert isinstance(data, list)
        assert len(data) > 0

        # Verify each element has expected fields
        for item in data:
            assert isinstance(item, dict)
            # All elements should have sourceName except ActivitySummary
            if "dateComponents" not in item:  # Not ActivitySummary
                assert "sourceName" in item

            # Records should have type field
            if "type" in item and "workoutActivityType" not in item:
                assert "startDate" in item
                assert "endDate" in item

            # Workouts should have workout-specific fields
            if "workoutActivityType" in item:
                assert "startDate" in item
                assert "endDate" in item

            # Activity summaries should have date components
            if "dateComponents" in item:
                assert isinstance(item["dateComponents"], str)

    def test_workflow_preserves_data_integrity(
        self, temp_xml_file: Path, temp_output_file: Path
    ) -> None:
        """Test that data is preserved correctly through parse/export cycle."""
        # Create XML with known values
        xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<HealthData>
    <Record type="HKQuantityTypeIdentifierHeartRate"
            sourceName="Test Device"
            sourceVersion="1.0"
            unit="count/min"
            value="75"
            creationDate="2024-06-15 10:00:00 -0600"
            startDate="2024-06-15 10:00:00 -0600"
            endDate="2024-06-15 10:00:00 -0600">
        <MetadataEntry key="TestKey" value="TestValue"/>
    </Record>
</HealthData>
"""
        temp_xml_file.write_text(xml_content)

        # Parse
        parser = HealthDataParser(str(temp_xml_file))
        elements = list(parser.stream_elements())

        # Export
        exporter = JSONExporter(str(temp_output_file))
        exporter.export(elements)

        # Verify data integrity
        content = temp_output_file.read_text()
        data = json.loads(content)

        assert len(data) == 1
        record = data[0]

        # Verify all fields preserved
        assert record["type"] == "HKQuantityTypeIdentifierHeartRate"
        assert record["sourceName"] == "Test Device"
        assert record["sourceVersion"] == "1.0"
        assert record["unit"] == "count/min"
        assert record["value"] == "75"
        assert "2024-06-15" in record["startDate"]

        # Verify metadata preserved
        assert "metadata" in record
        assert len(record["metadata"]) == 1
        assert record["metadata"][0]["key"] == "TestKey"
        assert record["metadata"][0]["value"] == "TestValue"
