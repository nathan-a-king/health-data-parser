"""User selection interface for data types"""

from rich.console import Console
from rich.prompt import Prompt
from rich.table import Table

console = Console()


class TypeSelector:
    """Handles user selection of data types"""

    def __init__(self, types_dict: dict[str, list[str]]):
        self.types_dict = types_dict
        self.numbered_types = self._create_numbered_list()

    def _create_numbered_list(self) -> list[tuple[int, str, str]]:
        """
        Create flat numbered list: [(1, 'Record', 'HKQuantityTypeIdentifierHeartRate'), ...]

        Returns:
            List of tuples (number, element_type, subtype)
        """
        numbered = []
        index = 1

        for element_type in sorted(self.types_dict.keys()):
            for subtype in self.types_dict[element_type]:
                numbered.append((index, element_type, subtype))
                index += 1

        return numbered

    def display_types(self):
        """Display all available types in a formatted table"""
        table = Table(title="Available Health Data Types", show_lines=True)
        table.add_column("Number", justify="right", style="cyan", no_wrap=True)
        table.add_column("Category", style="magenta")
        table.add_column("Type", style="green")

        for num, element_type, subtype in self.numbered_types:
            # Make type names more readable
            display_name = (
                subtype.replace("HKQuantityTypeIdentifier", "")
                .replace("HKCategoryTypeIdentifier", "")
                .replace("HKWorkoutActivityType", "")
                .replace("HKDataType", "")
            )
            table.add_row(str(num), element_type, display_name)

        console.print(table)
        console.print(f"\n[bold]Total: {len(self.numbered_types)} types available[/bold]\n")

    def parse_selection(self, selection_str: str) -> set[int]:
        """
        Parse user input like "1,3,5-8,12" into set of numbers.

        Args:
            selection_str: User input string

        Returns:
            Set of selected numbers

        Raises:
            ValueError: If input format is invalid
        """
        selected = set()

        # Split by comma
        parts = selection_str.split(",")

        for part in parts:
            part = part.strip()

            # Range like "5-8"
            if "-" in part:
                try:
                    start, end = part.split("-")
                    start = int(start.strip())
                    end = int(end.strip())

                    if start > end:
                        raise ValueError(f"Invalid range: {part} (start > end)")

                    for num in range(start, end + 1):
                        if 1 <= num <= len(self.numbered_types):
                            selected.add(num)
                        else:
                            raise ValueError(
                                f"Number {num} out of range (1-{len(self.numbered_types)})"
                            )

                except ValueError as e:
                    if "invalid literal" in str(e):
                        raise ValueError(f"Invalid range format: {part}")
                    raise

            # Single number
            else:
                try:
                    num = int(part)
                    if 1 <= num <= len(self.numbered_types):
                        selected.add(num)
                    else:
                        raise ValueError(
                            f"Number {num} out of range (1-{len(self.numbered_types)})"
                        )
                except ValueError:
                    raise ValueError(f"Invalid number: {part}")

        return selected

    def get_user_selection(self) -> list[tuple[str, str]]:
        """
        Prompt user to select types and return selected (element_type, subtype) tuples.

        Returns:
            List of (element_type, subtype) tuples
        """
        while True:
            try:
                selection_str = Prompt.ask(
                    "\n[bold]Enter type numbers to export[/bold] (e.g., '1,3,5-8,12' or 'all')"
                )

                if selection_str.lower() == "all":
                    selected_numbers = set(range(1, len(self.numbered_types) + 1))
                else:
                    selected_numbers = self.parse_selection(selection_str)

                if not selected_numbers:
                    console.print("[red]No types selected. Please try again.[/red]")
                    continue

                # Convert numbers to (element_type, subtype) tuples
                selected_types = []
                for num in sorted(selected_numbers):
                    _, element_type, subtype = self.numbered_types[num - 1]
                    selected_types.append((element_type, subtype))

                console.print(f"\n[green]Selected {len(selected_types)} types[/green]")
                return selected_types

            except ValueError as e:
                console.print(f"[red]Error: {e}[/red]")
                continue
