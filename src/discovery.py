"""Type discovery scanner for Apple Health data"""

import logging
from collections import defaultdict

from lxml import etree
from rich.progress import Progress, SpinnerColumn, TextColumn

logger = logging.getLogger(__name__)


class TypeDiscovery:
    """Discovers all unique data types in the export.xml file"""

    def __init__(self, xml_file_path: str):
        self.xml_file_path = xml_file_path

    def discover_types(self) -> dict[str, list[str]]:
        """
        Scan XML file and return dictionary of element types to their subtypes.

        Returns:
            {
                'Record': ['HKQuantityTypeIdentifierHeartRate', 'HKQuantityTypeIdentifierSteps', ...],
                'Workout': ['HKWorkoutActivityTypeRunning', 'HKWorkoutActivityTypeCycling', ...],
                'ActivitySummary': ['ActivitySummary'],
                'Audiogram': ['Audiogram']
            }
        """
        types_dict = defaultdict(set)

        with Progress(
            SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=False
        ) as progress:
            task = progress.add_task("[cyan]Scanning export.xml for data types...", total=None)

            context = etree.iterparse(
                self.xml_file_path,
                events=("end",),
                tag=("Record", "Workout", "ActivitySummary", "Audiogram"),
                huge_tree=True,
            )

            count = 0
            for event, elem in context:
                try:
                    if elem.tag == "Record":
                        record_type = elem.get("type")
                        if record_type:
                            types_dict["Record"].add(record_type)

                    elif elem.tag == "Workout":
                        workout_type = elem.get("workoutActivityType")
                        if workout_type:
                            types_dict["Workout"].add(workout_type)

                    elif elem.tag == "ActivitySummary":
                        types_dict["ActivitySummary"].add("ActivitySummary")

                    elif elem.tag == "Audiogram":
                        types_dict["Audiogram"].add("Audiogram")

                    count += 1
                    if count % 100000 == 0:
                        progress.update(task, description=f"[cyan]Scanned {count:,} elements...")

                    # Clear element to free memory
                    elem.clear()
                    while elem.getprevious() is not None:
                        del elem.getparent()[0]

                except Exception as e:
                    logger.error(f"Error during type discovery: {e}")
                    continue

            progress.update(
                task, description=f"[green]Scan complete! Found {count:,} total elements"
            )

        # Convert sets to sorted lists
        return {k: sorted(list(v)) for k, v in types_dict.items()}
