import argparse
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

from fin_metrics.loader import load_csv
from fin_metrics.metrics import (
    annualized_volatility,
    cumulative_return,
    daily_return,
    maximum_drawdown,
)
from fin_metrics.utils.exceptions import ApplicationError


def parse_arguments() -> Path:
    parser = argparse.ArgumentParser(
        prog="fin-metrics",
        description="Python CLI tool and library for quantitative financial risk and performance analysis."
    )
    parser.add_argument("file", type=Path, help="Path to the csv file.")
    args = parser.parse_args()
    return args.file

def main() -> None:
    try:
        ticker: str = input("Ticker: ")
        csv_entries: defaultdict[str, dict[date, float]] = load_csv(parse_arguments())
        print(daily_return(csv_entries, ticker, date.fromisoformat("2026-12-17")))
        print(cumulative_return(csv_entries, ticker))
        print(annualized_volatility(csv_entries, ticker))
        print(maximum_drawdown(csv_entries, ticker))
    except ApplicationError as err:
        print(f"Error: {err}")
        sys.exit(1) 
if __name__ == "__main__":
    main()
