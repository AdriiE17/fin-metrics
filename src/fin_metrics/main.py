import argparse
import sys
from pathlib import Path
from datetime import date
from collections import defaultdict

from fin_metrics.loader import load_csv
from fin_metrics.utils.exceptions import ApplicationError
from fin_metrics.metrics import daily_return
from fin_metrics.metrics import cumulative_return
from fin_metrics.metrics import annualized_volatility


def parse_arguments() -> Path:
    parser = argparse.ArgumentParser(
        prog="fin-metrics",
        description="Herramienta CLI y librería en Python para el análisis cuantitativo de riesgo y rendimiento financiero."
    )
    parser.add_argument("file", type=Path, help="Path to the csv file.")
    args = parser.parse_args()
    return args.file

def main() -> None:
    try:
        csv_entries: defaultdict[str, dict[date, float]] = load_csv(parse_arguments())
        print(daily_return(csv_entries, "GOOGL", date.fromisoformat("2026-12-17")))
        print(cumulative_return(csv_entries, "GOOGL"))
        print(annualized_volatility(csv_entries, "GOOGL"))
    except ApplicationError as err:
        print(f"Error: {err}")
        sys.exit(1) 
if __name__ == "__main__":
    main()
