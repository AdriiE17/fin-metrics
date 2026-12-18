import argparse
import sys
from pathlib import Path

from fin_metrics.loader import load_csv
from fin_metrics.utils.exceptions import ApplicationError
from fin_metrics.utils.price_record import PriceRecord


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
        csv_entries: list[PriceRecord] = load_csv(parse_arguments())
    except ApplicationError as err:
        print(f"Error: {err}")
        sys.exit(1)
    print(csv_entries)

if __name__ == "__main__":
    main()
