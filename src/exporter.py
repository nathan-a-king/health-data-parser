"""JSON exporter for health data"""

import json

from rich.progress import BarColumn, Progress, TextColumn, TimeRemainingColumn

from .models import BaseHealthElement


class JSONExporter:
    """Exports health elements to JSON file"""

    def __init__(self, output_file: str):
        self.output_file = output_file

    def export(self, elements: list[BaseHealthElement], total_count: int = None) -> int:
        """
        Export elements to JSON file with progress indication.

        Args:
            elements: List of health elements
            total_count: Total count for progress bar (optional)

        Returns:
            Number of records exported
        """
        with open(self.output_file, "w", encoding="utf-8") as f:
            # Write opening bracket
            f.write("[\n")

            with Progress(
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
                TimeRemainingColumn(),
            ) as progress:
                task = progress.add_task(
                    "[cyan]Exporting to JSON...",
                    total=total_count if total_count else len(elements),
                )

                first = True
                count = 0

                for element in elements:
                    # Add comma before all but first element
                    if not first:
                        f.write(",\n")
                    first = False

                    # Write JSON object with 2-space indent
                    json.dump(element.to_dict(), f, indent=2)

                    count += 1
                    progress.update(task, advance=1)

            # Write closing bracket
            f.write("\n]\n")

        return count
