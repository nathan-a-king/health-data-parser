"""Streaming XML parser for Apple Health export.xml"""

import logging
from collections.abc import Iterator
from datetime import datetime

from dateutil.parser import parse as parse_date_util
from lxml import etree

from .models import (
    ActivitySummary,
    Audiogram,
    BaseHealthElement,
    HealthRecord,
    MetadataEntry,
    Workout,
    WorkoutEvent,
    WorkoutStatistics,
)

logger = logging.getLogger(__name__)


class HealthDataParser:
    """Streaming XML parser for Apple Health export.xml"""

    def __init__(self, xml_file_path: str):
        self.xml_file_path = xml_file_path

    def parse_date(self, date_str: str | None) -> datetime | None:
        """
        Parse Apple Health date format: '2025-06-15 16:14:39 -0600'

        Args:
            date_str: Date string to parse

        Returns:
            datetime object or None if parsing fails
        """
        if not date_str:
            return None
        try:
            return parse_date_util(date_str)
        except Exception as e:
            logger.warning(f"Failed to parse date '{date_str}': {e}")
            return None

    def parse_record(self, elem) -> HealthRecord:
        """
        Parse a Record element with nested children

        Args:
            elem: lxml Element for Record

        Returns:
            HealthRecord instance
        """
        record = HealthRecord(
            type=elem.get("type"),
            source_name=elem.get("sourceName"),
            source_version=elem.get("sourceVersion"),
            device=elem.get("device"),
            unit=elem.get("unit"),
            value=elem.get("value"),
            creation_date=self.parse_date(elem.get("creationDate")),
            start_date=self.parse_date(elem.get("startDate")),
            end_date=self.parse_date(elem.get("endDate")),
        )

        # Parse nested children
        for child in elem:
            if child.tag == "MetadataEntry":
                record.metadata.append(
                    MetadataEntry(key=child.get("key"), value=child.get("value"))
                )
            elif child.tag == "HeartRateVariabilityMetadataList":
                # Parse nested InstantaneousBeatsPerMinute elements
                hrv_list = []
                for bpm in child:
                    if bpm.tag == "InstantaneousBeatsPerMinute":
                        hrv_list.append({"bpm": bpm.get("bpm"), "time": bpm.get("time")})
                record.hrv_metadata = hrv_list

        return record

    def parse_workout(self, elem) -> Workout:
        """
        Parse a Workout element with nested children

        Args:
            elem: lxml Element for Workout

        Returns:
            Workout instance
        """
        workout = Workout(
            workout_activity_type=elem.get("workoutActivityType"),
            source_name=elem.get("sourceName"),
            start_date=self.parse_date(elem.get("startDate")),
            end_date=self.parse_date(elem.get("endDate")),
            duration=elem.get("duration"),
            duration_unit=elem.get("durationUnit"),
            total_distance=elem.get("totalDistance"),
            total_distance_unit=elem.get("totalDistanceUnit"),
            total_energy_burned=elem.get("totalEnergyBurned"),
            total_energy_burned_unit=elem.get("totalEnergyBurnedUnit"),
            source_version=elem.get("sourceVersion"),
            device=elem.get("device"),
            creation_date=self.parse_date(elem.get("creationDate")),
        )

        # Parse nested children
        for child in elem:
            if child.tag == "MetadataEntry":
                workout.metadata.append(
                    MetadataEntry(key=child.get("key"), value=child.get("value"))
                )
            elif child.tag == "WorkoutStatistics":
                workout.statistics.append(
                    WorkoutStatistics(
                        type=child.get("type"),
                        start_date=self.parse_date(child.get("startDate")),
                        end_date=self.parse_date(child.get("endDate")),
                        average=child.get("average"),
                        minimum=child.get("minimum"),
                        maximum=child.get("maximum"),
                        sum=child.get("sum"),
                        unit=child.get("unit"),
                    )
                )
            elif child.tag == "WorkoutEvent":
                workout.events.append(
                    WorkoutEvent(
                        type=child.get("type"),
                        date=self.parse_date(child.get("date")),
                        duration=child.get("duration"),
                        duration_unit=child.get("durationUnit"),
                    )
                )

        return workout

    def parse_activity_summary(self, elem) -> ActivitySummary:
        """
        Parse an ActivitySummary element

        Args:
            elem: lxml Element for ActivitySummary

        Returns:
            ActivitySummary instance
        """
        return ActivitySummary(
            date_components=elem.get("dateComponents"),
            active_energy_burned=elem.get("activeEnergyBurned"),
            active_energy_burned_goal=elem.get("activeEnergyBurnedGoal"),
            active_energy_burned_unit=elem.get("activeEnergyBurnedUnit"),
            apple_move_time=elem.get("appleMoveTime"),
            apple_move_time_goal=elem.get("appleMoveTimeGoal"),
            apple_exercise_time=elem.get("appleExerciseTime"),
            apple_exercise_time_goal=elem.get("appleExerciseTimeGoal"),
            apple_stand_hours=elem.get("appleStandHours"),
            apple_stand_hours_goal=elem.get("appleStandHoursGoal"),
        )

    def parse_audiogram(self, elem) -> Audiogram:
        """
        Parse an Audiogram element with nested SensitivityPoint children

        Args:
            elem: lxml Element for Audiogram

        Returns:
            Audiogram instance
        """
        audiogram = Audiogram(
            type=elem.get("type"),
            source_name=elem.get("sourceName"),
            source_version=elem.get("sourceVersion"),
            device=elem.get("device"),
            creation_date=self.parse_date(elem.get("creationDate")),
            start_date=self.parse_date(elem.get("startDate")),
            end_date=self.parse_date(elem.get("endDate")),
        )

        # Parse nested children
        for child in elem:
            if child.tag == "SensitivityPoint":
                point = {}
                for attr in [
                    "frequencyValue",
                    "frequencyUnit",
                    "leftEarValue",
                    "leftEarUnit",
                    "rightEarValue",
                    "rightEarUnit",
                    "leftEarMasked",
                    "rightEarMasked",
                ]:
                    val = child.get(attr)
                    if val:
                        point[attr] = val
                audiogram.sensitivity_points.append(point)
            elif child.tag == "MetadataEntry":
                audiogram.metadata.append(
                    MetadataEntry(key=child.get("key"), value=child.get("value"))
                )

        return audiogram

    def stream_elements(self) -> Iterator[BaseHealthElement]:
        """
        Stream health elements from XML file one at a time.
        Uses iterparse for memory efficiency with 1.5GB file.

        Yields:
            BaseHealthElement instances (HealthRecord, Workout, ActivitySummary, Audiogram)
        """
        context = etree.iterparse(
            self.xml_file_path,
            events=("end",),
            tag=("Record", "Workout", "ActivitySummary", "Audiogram"),
            huge_tree=True,  # Handle large files
        )

        for event, elem in context:
            try:
                if elem.tag == "Record":
                    yield self.parse_record(elem)
                elif elem.tag == "Workout":
                    yield self.parse_workout(elem)
                elif elem.tag == "ActivitySummary":
                    yield self.parse_activity_summary(elem)
                elif elem.tag == "Audiogram":
                    yield self.parse_audiogram(elem)

                # Clear element to free memory
                elem.clear()
                while elem.getprevious() is not None:
                    del elem.getparent()[0]

            except Exception as e:
                logger.error(f"Error parsing {elem.tag}: {e}")
                continue

        del context
