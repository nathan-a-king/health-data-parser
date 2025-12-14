"""Unit tests for JSON exporter."""

import json
from datetime import datetime
from pathlib import Path

from src.exporter import JSONExporter
from src.models import ActivitySummary, HealthRecord, Workout


class TestJSONExporter:
    """Tests for JSONExporter class."""

    def test_initialization(self) -> None:
        """Test JSONExporter initialization."""
        exporter = JSONExporter("/path/to/output.json")
        assert exporter.output_file == "/path/to/output.json"

    def test_export_creates_valid_json(self, temp_output_file: Path) -> None:
        """Test that export creates valid JSON file."""
        records = [
            HealthRecord(
                type="HKQuantityTypeIdentifierHeartRate",
                source_name="Apple Watch",
                start_date=datetime(2024, 6, 15, 10, 30, 0),
                end_date=datetime(2024, 6, 15, 10, 30, 0),
                value="72",
                unit="count/min",
            ),
            HealthRecord(
                type="HKQuantityTypeIdentifierStepCount",
                source_name="iPhone",
                start_date=datetime(2024, 6, 15, 11, 0, 0),
                end_date=datetime(2024, 6, 15, 11, 0, 0),
                value="1000",
                unit="count",
            ),
        ]

        exporter = JSONExporter(str(temp_output_file))
        count = exporter.export(records)

        # Verify file was created and contains valid JSON
        assert temp_output_file.exists()
        content = temp_output_file.read_text()
        data = json.loads(content)  # Will raise if invalid JSON
        assert isinstance(data, list)
        assert len(data) == 2
        assert count == 2

    def test_export_empty_list(self, temp_output_file: Path) -> None:
        """Test exporting empty list of elements."""
        exporter = JSONExporter(str(temp_output_file))
        count = exporter.export([])

        content = temp_output_file.read_text()
        data = json.loads(content)

        assert data == []
        assert count == 0

    def test_export_single_element(self, temp_output_file: Path) -> None:
        """Test exporting single element."""
        record = HealthRecord(
            type="HKQuantityTypeIdentifierHeartRate",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 15, 10, 30, 0),
            end_date=datetime(2024, 6, 15, 10, 30, 0),
            value="72",
            unit="count/min",
        )

        exporter = JSONExporter(str(temp_output_file))
        count = exporter.export([record])

        content = temp_output_file.read_text()
        data = json.loads(content)

        assert len(data) == 1
        assert data[0]["type"] == "HKQuantityTypeIdentifierHeartRate"
        assert data[0]["value"] == "72"
        assert count == 1

    def test_export_multiple_element_types(self, temp_output_file: Path) -> None:
        """Test exporting multiple different element types."""
        elements = [
            HealthRecord(
                type="HKQuantityTypeIdentifierHeartRate",
                source_name="Apple Watch",
                start_date=datetime(2024, 6, 15, 10, 30, 0),
                end_date=datetime(2024, 6, 15, 10, 30, 0),
                value="72",
            ),
            Workout(
                workout_activity_type="HKWorkoutActivityTypeRunning",
                source_name="Apple Watch",
                start_date=datetime(2024, 6, 15, 6, 0, 0),
                end_date=datetime(2024, 6, 15, 6, 45, 30),
            ),
            ActivitySummary(date_components="2024-06-15", active_energy_burned="550.5"),
        ]

        exporter = JSONExporter(str(temp_output_file))
        count = exporter.export(elements)

        content = temp_output_file.read_text()
        data = json.loads(content)

        assert len(data) == 3
        assert "type" in data[0]  # HealthRecord
        assert "workoutActivityType" in data[1]  # Workout
        assert "dateComponents" in data[2]  # ActivitySummary
        assert count == 3

    def test_export_correct_json_format(self, temp_output_file: Path) -> None:
        """Test that exported JSON has correct formatting."""
        record = HealthRecord(
            type="HKQuantityTypeIdentifierHeartRate",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 15, 10, 30, 0),
            end_date=datetime(2024, 6, 15, 10, 30, 0),
        )

        exporter = JSONExporter(str(temp_output_file))
        exporter.export([record])

        content = temp_output_file.read_text()

        # Should start with [ and end with ]
        assert content.startswith("[\n")
        assert content.endswith("\n]\n")

        # Verify indentation (2 spaces)
        lines = content.split("\n")
        # Find a line with indentation
        for line in lines:
            if line.strip().startswith('"type"'):
                # Should have 2-space indentation
                assert line.startswith("  ")
                break

    def test_export_returns_correct_count(self, temp_output_file: Path) -> None:
        """Test that export returns correct count of exported records."""
        records = [
            HealthRecord(
                type=f"Type{i}",
                source_name="Test",
                start_date=datetime(2024, 6, 15, 10, i, 0),
                end_date=datetime(2024, 6, 15, 10, i, 0),
            )
            for i in range(10)
        ]

        exporter = JSONExporter(str(temp_output_file))
        count = exporter.export(records)

        assert count == 10

    def test_export_overwrites_existing_file(self, temp_output_file: Path) -> None:
        """Test that export overwrites existing file."""
        # Write some initial content
        temp_output_file.write_text("old content")

        record = HealthRecord(
            type="HKQuantityTypeIdentifierHeartRate",
            source_name="Apple Watch",
            start_date=datetime(2024, 6, 15, 10, 30, 0),
            end_date=datetime(2024, 6, 15, 10, 30, 0),
        )

        exporter = JSONExporter(str(temp_output_file))
        exporter.export([record])

        content = temp_output_file.read_text()

        # Should not contain old content
        assert "old content" not in content
        # Should contain valid JSON
        data = json.loads(content)
        assert len(data) == 1

    def test_export_proper_comma_placement(self, temp_output_file: Path) -> None:
        """Test that commas are placed correctly between elements."""
        records = [
            HealthRecord(
                type=f"Type{i}",
                source_name="Test",
                start_date=datetime(2024, 6, 15, 10, i, 0),
                end_date=datetime(2024, 6, 15, 10, i, 0),
            )
            for i in range(3)
        ]

        exporter = JSONExporter(str(temp_output_file))
        exporter.export(records)

        content = temp_output_file.read_text()

        # Verify it's valid JSON (commas in right places)
        data = json.loads(content)
        assert len(data) == 3

        # Verify no trailing comma
        # Split by '}' and check second-to-last doesn't have extra comma
        assert not content.rstrip().endswith(",]")
