"""Shared pytest fixtures for all tests."""

import tempfile
from collections.abc import Generator
from datetime import datetime
from pathlib import Path

import pytest


@pytest.fixture
def fixtures_dir() -> Path:
    """Return path to fixtures directory."""
    return Path(__file__).parent / "fixtures"


@pytest.fixture
def sample_record_xml(fixtures_dir: Path) -> str:
    """Load sample record XML fixture."""
    return (fixtures_dir / "sample_records.xml").read_text()


@pytest.fixture
def sample_workout_xml(fixtures_dir: Path) -> str:
    """Load sample workout XML fixture."""
    return (fixtures_dir / "sample_workouts.xml").read_text()


@pytest.fixture
def sample_activity_summary_xml(fixtures_dir: Path) -> str:
    """Load sample activity summary XML fixture."""
    return (fixtures_dir / "sample_activity_summaries.xml").read_text()


@pytest.fixture
def sample_audiogram_xml(fixtures_dir: Path) -> str:
    """Load sample audiogram XML fixture."""
    return (fixtures_dir / "sample_audiograms.xml").read_text()


@pytest.fixture
def sample_complete_export(fixtures_dir: Path) -> Path:
    """Return path to complete export XML fixture."""
    return fixtures_dir / "complete_export.xml"


@pytest.fixture
def sample_edge_cases(fixtures_dir: Path) -> Path:
    """Return path to edge cases XML fixture."""
    return fixtures_dir / "edge_cases.xml"


@pytest.fixture
def temp_output_file() -> Generator[Path]:
    """Create temporary output file for tests."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        temp_path = Path(f.name)
    yield temp_path
    if temp_path.exists():
        temp_path.unlink()


@pytest.fixture
def temp_xml_file() -> Generator[Path]:
    """Create temporary XML file for tests."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".xml", delete=False) as f:
        temp_path = Path(f.name)
    yield temp_path
    if temp_path.exists():
        temp_path.unlink()


@pytest.fixture
def sample_datetime() -> datetime:
    """Return a consistent datetime for testing."""
    return datetime(2024, 6, 15, 10, 30, 0)
