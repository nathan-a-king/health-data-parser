#!/usr/bin/env python3
"""Main CLI entry point for Apple Health data parser"""

import argparse
import logging
import sys
from pathlib import Path

from rich.console import Console
from rich.logging import RichHandler
from rich.progress import Progress, SpinnerColumn, TextColumn

from .discovery import TypeDiscovery
from .exporter import JSONExporter
from .filters import HealthDataFilter, parse_date_arg
from .parser import HealthDataParser
from .selector import TypeSelector

console = Console()

# Setup logging
logging.basicConfig(
    level=logging.INFO, format="%(message)s", handlers=[RichHandler(rich_tracebacks=True)]
)
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(
        description="Parse and export Apple Health data from export.xml to JSON",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Interactive mode - scan types and select interactively
  python -m src.main apple_health_export/export.xml output.json

  # With date range
  python -m src.main apple_health_export/export.xml output.json --start-date 2024-01-01 --end-date 2024-12-31

  # Quick export of all data
  python -m src.main apple_health_export/export.xml output.json --all-types
        """,
    )

    parser.add_argument("input_file", type=str, help="Path to Apple Health export.xml file")

    parser.add_argument("output_file", type=str, help="Path to output JSON file")

    parser.add_argument(
        "--start-date", type=str, help='Start date for filtering (e.g., "2024-01-01")', default=None
    )

    parser.add_argument(
        "--end-date", type=str, help='End date for filtering (e.g., "2024-12-31")', default=None
    )

    parser.add_argument(
        "--all-types",
        action="store_true",
        help="Export all data types without interactive selection",
    )

    parser.add_argument("--verbose", action="store_true", help="Enable verbose logging")

    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    # Validate input file
    input_path = Path(args.input_file)
    if not input_path.exists():
        console.print(f"[red]Error: Input file not found: {args.input_file}[/red]")
        sys.exit(1)

    # Parse date arguments
    start_date = None
    end_date = None

    try:
        if args.start_date:
            start_date = parse_date_arg(args.start_date)
            console.print(f"[green]Start date: {start_date.strftime('%Y-%m-%d')}[/green]")

        if args.end_date:
            end_date = parse_date_arg(args.end_date)
            console.print(f"[green]End date: {end_date.strftime('%Y-%m-%d')}[/green]")

    except ValueError as e:
        console.print(f"[red]{e}[/red]")
        sys.exit(1)

    # Step 1: Discover available types
    console.print("\n[bold cyan]Step 1: Discovering available data types...[/bold cyan]")
    discovery = TypeDiscovery(str(input_path))
    types_dict = discovery.discover_types()

    # Step 2: User type selection
    console.print("\n[bold cyan]Step 2: Select data types to export[/bold cyan]")
    selector = TypeSelector(types_dict)
    selector.display_types()

    if args.all_types:
        selected_types = []
        for element_type, subtypes in types_dict.items():
            for subtype in subtypes:
                selected_types.append((element_type, subtype))
        console.print(f"[green]Exporting all {len(selected_types)} types[/green]")
    else:
        selected_types = selector.get_user_selection()

    # Step 3: Parse and filter
    console.print("\n[bold cyan]Step 3: Parsing and filtering data...[/bold cyan]")

    data_parser = HealthDataParser(str(input_path))
    data_filter = HealthDataFilter(
        start_date=start_date, end_date=end_date, selected_types=set(selected_types)
    )

    # Collect filtered elements
    filtered_elements = []

    with Progress(
        SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=False
    ) as progress:
        task = progress.add_task("[cyan]Parsing XML...", total=None)

        count = 0
        for element in data_parser.stream_elements():
            if data_filter.should_include(element):
                filtered_elements.append(element)

            count += 1
            if count % 100000 == 0:
                progress.update(
                    task,
                    description=f"[cyan]Parsed {count:,} elements, {len(filtered_elements):,} matched",
                )

        progress.update(
            task,
            description=f"[green]Complete! {len(filtered_elements):,} of {count:,} elements matched filters",
        )

    if not filtered_elements:
        console.print("\n[yellow]Warning: No elements matched the specified filters[/yellow]")
        sys.exit(0)

    # Step 4: Export to JSON
    console.print("\n[bold cyan]Step 4: Exporting to JSON...[/bold cyan]")
    exporter = JSONExporter(args.output_file)
    exported_count = exporter.export(filtered_elements, len(filtered_elements))

    console.print(
        f"\n[bold green]Success![/bold green] Exported {exported_count:,} records to {args.output_file}"
    )

    # Show file size
    output_path = Path(args.output_file)
    size_mb = output_path.stat().st_size / (1024 * 1024)
    console.print(f"Output file size: {size_mb:.2f} MB")


if __name__ == "__main__":
    main()
