"""Data models for Apple Health elements"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class MetadataEntry:
    """Metadata key-value pair attached to health records"""

    key: str
    value: str


@dataclass
class BaseHealthElement(ABC):
    """Base class for all health data elements"""

    element_type: str = field(init=False)
    date_for_filtering: datetime | None = field(init=False)

    @abstractmethod
    def to_dict(self) -> dict[str, Any]:
        """Convert to JSON-serializable dict"""
        pass


@dataclass
class HealthRecord(BaseHealthElement):
    """Represents a Record element from Apple Health export"""

    type: str
    source_name: str
    start_date: datetime
    end_date: datetime
    source_version: str | None = None
    device: str | None = None
    unit: str | None = None
    value: str | None = None
    creation_date: datetime | None = None
    metadata: list[MetadataEntry] = field(default_factory=list)
    hrv_metadata: list[dict[str, str]] = field(default_factory=list)

    def __post_init__(self):
        self.element_type = "Record"
        self.date_for_filtering = self.start_date

    def to_dict(self) -> dict[str, Any]:
        result = {
            "type": self.type,
            "sourceName": self.source_name,
            "startDate": self.start_date.isoformat() if self.start_date else None,
            "endDate": self.end_date.isoformat() if self.end_date else None,
        }
        if self.value:
            result["value"] = self.value
        if self.unit:
            result["unit"] = self.unit
        if self.source_version:
            result["sourceVersion"] = self.source_version
        if self.device:
            result["device"] = self.device
        if self.creation_date:
            result["creationDate"] = self.creation_date.isoformat()
        if self.metadata:
            result["metadata"] = [{"key": m.key, "value": m.value} for m in self.metadata]
        if self.hrv_metadata:
            result["hrvMetadata"] = self.hrv_metadata
        return result


@dataclass
class WorkoutStatistics:
    """Statistics for a workout (average heart rate, distance, etc.)"""

    type: str
    start_date: datetime
    end_date: datetime
    average: str | None = None
    minimum: str | None = None
    maximum: str | None = None
    sum: str | None = None
    unit: str | None = None

    def to_dict(self) -> dict[str, Any]:
        result = {
            "type": self.type,
            "startDate": self.start_date.isoformat() if self.start_date else None,
            "endDate": self.end_date.isoformat() if self.end_date else None,
        }
        if self.average:
            result["average"] = self.average
        if self.minimum:
            result["minimum"] = self.minimum
        if self.maximum:
            result["maximum"] = self.maximum
        if self.sum:
            result["sum"] = self.sum
        if self.unit:
            result["unit"] = self.unit
        return result


@dataclass
class WorkoutEvent:
    """Events during a workout (pause, resume, lap, etc.)"""

    type: str
    date: datetime
    duration: str | None = None
    duration_unit: str | None = None

    def to_dict(self) -> dict[str, Any]:
        result = {
            "type": self.type,
            "date": self.date.isoformat() if self.date else None,
        }
        if self.duration:
            result["duration"] = self.duration
            result["durationUnit"] = self.duration_unit
        return result


@dataclass
class Workout(BaseHealthElement):
    """Represents a Workout element from Apple Health export"""

    workout_activity_type: str
    source_name: str
    start_date: datetime
    end_date: datetime
    duration: str | None = None
    duration_unit: str | None = None
    total_distance: str | None = None
    total_distance_unit: str | None = None
    total_energy_burned: str | None = None
    total_energy_burned_unit: str | None = None
    source_version: str | None = None
    device: str | None = None
    creation_date: datetime | None = None
    metadata: list[MetadataEntry] = field(default_factory=list)
    statistics: list[WorkoutStatistics] = field(default_factory=list)
    events: list[WorkoutEvent] = field(default_factory=list)

    def __post_init__(self):
        self.element_type = "Workout"
        self.date_for_filtering = self.start_date

    def to_dict(self) -> dict[str, Any]:
        result = {
            "workoutActivityType": self.workout_activity_type,
            "sourceName": self.source_name,
            "startDate": self.start_date.isoformat() if self.start_date else None,
            "endDate": self.end_date.isoformat() if self.end_date else None,
        }
        if self.duration:
            result["duration"] = self.duration
            result["durationUnit"] = self.duration_unit
        if self.total_distance:
            result["totalDistance"] = self.total_distance
            result["totalDistanceUnit"] = self.total_distance_unit
        if self.total_energy_burned:
            result["totalEnergyBurned"] = self.total_energy_burned
            result["totalEnergyBurnedUnit"] = self.total_energy_burned_unit
        if self.source_version:
            result["sourceVersion"] = self.source_version
        if self.device:
            result["device"] = self.device
        if self.creation_date:
            result["creationDate"] = self.creation_date.isoformat()
        if self.metadata:
            result["metadata"] = [{"key": m.key, "value": m.value} for m in self.metadata]
        if self.statistics:
            result["statistics"] = [s.to_dict() for s in self.statistics]
        if self.events:
            result["events"] = [e.to_dict() for e in self.events]
        return result


@dataclass
class ActivitySummary(BaseHealthElement):
    """Represents an ActivitySummary element (daily activity rings)"""

    date_components: str
    active_energy_burned: str | None = None
    active_energy_burned_goal: str | None = None
    active_energy_burned_unit: str | None = None
    apple_move_time: str | None = None
    apple_move_time_goal: str | None = None
    apple_exercise_time: str | None = None
    apple_exercise_time_goal: str | None = None
    apple_stand_hours: str | None = None
    apple_stand_hours_goal: str | None = None

    def __post_init__(self):
        self.element_type = "ActivitySummary"
        # Parse dateComponents to datetime for filtering
        try:
            self.date_for_filtering = datetime.strptime(self.date_components, "%Y-%m-%d")
        except (ValueError, AttributeError):
            self.date_for_filtering = None

    def to_dict(self) -> dict[str, Any]:
        result = {
            "dateComponents": self.date_components,
        }
        if self.active_energy_burned:
            result["activeEnergyBurned"] = self.active_energy_burned
        if self.active_energy_burned_goal:
            result["activeEnergyBurnedGoal"] = self.active_energy_burned_goal
        if self.active_energy_burned_unit:
            result["activeEnergyBurnedUnit"] = self.active_energy_burned_unit
        if self.apple_move_time:
            result["appleMoveTime"] = self.apple_move_time
        if self.apple_move_time_goal:
            result["appleMoveTimeGoal"] = self.apple_move_time_goal
        if self.apple_exercise_time:
            result["appleExerciseTime"] = self.apple_exercise_time
        if self.apple_exercise_time_goal:
            result["appleExerciseTimeGoal"] = self.apple_exercise_time_goal
        if self.apple_stand_hours:
            result["appleStandHours"] = self.apple_stand_hours
        if self.apple_stand_hours_goal:
            result["appleStandHoursGoal"] = self.apple_stand_hours_goal
        return result


@dataclass
class Audiogram(BaseHealthElement):
    """Represents an Audiogram element (hearing test)"""

    type: str
    source_name: str
    start_date: datetime
    end_date: datetime
    source_version: str | None = None
    device: str | None = None
    creation_date: datetime | None = None
    sensitivity_points: list[dict[str, str]] = field(default_factory=list)
    metadata: list[MetadataEntry] = field(default_factory=list)

    def __post_init__(self):
        self.element_type = "Audiogram"
        self.date_for_filtering = self.start_date

    def to_dict(self) -> dict[str, Any]:
        result = {
            "type": self.type,
            "sourceName": self.source_name,
            "startDate": self.start_date.isoformat() if self.start_date else None,
            "endDate": self.end_date.isoformat() if self.end_date else None,
        }
        if self.source_version:
            result["sourceVersion"] = self.source_version
        if self.device:
            result["device"] = self.device
        if self.creation_date:
            result["creationDate"] = self.creation_date.isoformat()
        if self.sensitivity_points:
            result["sensitivityPoints"] = self.sensitivity_points
        if self.metadata:
            result["metadata"] = [{"key": m.key, "value": m.value} for m in self.metadata]
        return result
