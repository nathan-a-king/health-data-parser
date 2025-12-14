"""Unit tests for type selector."""

import pytest

from src.selector import TypeSelector


class TestTypeSelector:
    """Tests for TypeSelector class."""

    @pytest.fixture
    def sample_types_dict(self):
        """Create sample types dictionary for testing."""
        return {
            "Record": [
                "HKQuantityTypeIdentifierHeartRate",
                "HKQuantityTypeIdentifierStepCount",
                "HKQuantityTypeIdentifierActiveEnergyBurned",
            ],
            "Workout": ["HKWorkoutActivityTypeRunning", "HKWorkoutActivityTypeCycling"],
            "ActivitySummary": ["ActivitySummary"],
            "Audiogram": ["Audiogram"],
        }

    def test_initialization(self, sample_types_dict) -> None:
        """Test TypeSelector initialization."""
        selector = TypeSelector(sample_types_dict)
        assert selector.types_dict == sample_types_dict
        assert len(selector.numbered_types) > 0

    def test_create_numbered_list_ordering(self, sample_types_dict) -> None:
        """Test that numbered list is ordered by element_type alphabetically."""
        selector = TypeSelector(sample_types_dict)

        # Should be ordered: ActivitySummary, Audiogram, Record, Workout
        assert selector.numbered_types[0][1] == "ActivitySummary"
        assert selector.numbered_types[1][1] == "Audiogram"
        assert selector.numbered_types[2][1] == "Record"

    def test_create_numbered_list_indexing(self, sample_types_dict) -> None:
        """Test that numbered list has correct 1-based indexing."""
        selector = TypeSelector(sample_types_dict)

        # First item should be numbered 1
        assert selector.numbered_types[0][0] == 1
        # Last item should be numbered len(numbered_types)
        assert selector.numbered_types[-1][0] == len(selector.numbered_types)
        # Numbers should be consecutive
        for i, (num, _, _) in enumerate(selector.numbered_types):
            assert num == i + 1

    def test_create_numbered_list_structure(self, sample_types_dict) -> None:
        """Test that numbered list has correct structure."""
        selector = TypeSelector(sample_types_dict)

        for item in selector.numbered_types:
            assert len(item) == 3  # (number, element_type, subtype)
            assert isinstance(item[0], int)
            assert isinstance(item[1], str)
            assert isinstance(item[2], str)

    def test_parse_selection_single_number(self, sample_types_dict) -> None:
        """Test parsing a single number."""
        selector = TypeSelector(sample_types_dict)
        result = selector.parse_selection("1")
        assert result == {1}

    def test_parse_selection_multiple_numbers(self, sample_types_dict) -> None:
        """Test parsing multiple comma-separated numbers."""
        selector = TypeSelector(sample_types_dict)
        result = selector.parse_selection("1,3,5")
        assert result == {1, 3, 5}

    def test_parse_selection_range(self, sample_types_dict) -> None:
        """Test parsing a range."""
        selector = TypeSelector(sample_types_dict)
        result = selector.parse_selection("2-5")
        assert result == {2, 3, 4, 5}

    def test_parse_selection_mixed_format(self, sample_types_dict) -> None:
        """Test parsing mixed single numbers and ranges."""
        selector = TypeSelector(sample_types_dict)
        result = selector.parse_selection("1,3,5-7")
        assert result == {1, 3, 5, 6, 7}

    def test_parse_selection_with_spaces(self, sample_types_dict) -> None:
        """Test parsing with whitespace."""
        selector = TypeSelector(sample_types_dict)
        result = selector.parse_selection(" 1 , 3 , 5 - 7 ")
        assert result == {1, 3, 5, 6, 7}

    def test_parse_selection_out_of_bounds_raises_error(self, sample_types_dict) -> None:
        """Test that out of bounds numbers raise ValueError."""
        selector = TypeSelector(sample_types_dict)
        max_num = len(selector.numbered_types)

        with pytest.raises(ValueError):
            selector.parse_selection(f"{max_num + 1}")

    def test_parse_selection_invalid_range_order_raises_error(self, sample_types_dict) -> None:
        """Test that reversed range (8-5) raises ValueError."""
        selector = TypeSelector(sample_types_dict)

        with pytest.raises(ValueError) as exc_info:
            selector.parse_selection("8-5")
        assert "start > end" in str(exc_info.value).lower()

    def test_parse_selection_invalid_format_raises_error(self, sample_types_dict) -> None:
        """Test that invalid formats raise ValueError."""
        selector = TypeSelector(sample_types_dict)

        # Non-numeric input
        with pytest.raises(ValueError):
            selector.parse_selection("abc")

        # Invalid range format
        with pytest.raises(ValueError):
            selector.parse_selection("1-2-3")

    def test_parse_selection_zero_raises_error(self, sample_types_dict) -> None:
        """Test that 0 is out of range (1-based indexing)."""
        selector = TypeSelector(sample_types_dict)

        with pytest.raises(ValueError):
            selector.parse_selection("0")

    def test_parse_selection_negative_number_raises_error(self, sample_types_dict) -> None:
        """Test that negative numbers raise ValueError."""
        selector = TypeSelector(sample_types_dict)

        with pytest.raises(ValueError):
            selector.parse_selection("-1")

    def test_parse_selection_range_boundary(self, sample_types_dict) -> None:
        """Test range including first and last valid numbers."""
        selector = TypeSelector(sample_types_dict)
        max_num = len(selector.numbered_types)

        result = selector.parse_selection(f"1-{max_num}")
        assert len(result) == max_num
        assert result == set(range(1, max_num + 1))
