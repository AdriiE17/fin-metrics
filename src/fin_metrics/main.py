"""CLI entry point for the fin-metrics application."""

import argparse
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

from rich.console import Console

from fin_metrics.cli import print_reports
from fin_metrics.loader import load_csv
from fin_metrics.utils.exceptions import ApplicationError


def parse_arguments() -> Path:
    """Parse CLI arguments and return the CSV file path."""
    parser = argparse.ArgumentParser(
        prog="fin-metrics",
        description="Python CLI tool and library for quantitative financial risk and performance analysis.",
    )
    parser.add_argument("file", type=Path, help="Path to the csv file.")
    args = parser.parse_args()
    return args.file


def main() -> None:
    """Execute the fin-metrics CLI workflow."""
    console = Console()
    try:
        csv_entries: defaultdict[str, dict[date, float]] = load_csv(parse_arguments())
        print_reports(csv_entries, console)
    except ApplicationError as err:
        console.print(f"[red]Error: {err}[/red]")
        sys.exit(1)


if __name__ == "__main__":
    main()
