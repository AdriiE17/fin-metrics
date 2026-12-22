"""Unit tests for checking the input is a valid CSV file."""

from collections import defaultdict
from datetime import date
from pathlib import Path

import pytest

from fin_metrics.loader import load_csv
from fin_metrics.utils.exceptions import ApplicationError, InvalidDataError

CSV_FILE = "date,ticker,close_price\n\
2026-12-15,AAPL,226.85\n\
2026-12-16,MSFT,443.75\n\
2026-12-17,MSFT,446.2\n\
2026-12-15,GOOGL,185.3\n\
2026-12-16,GOOGL,186.45\n\
2026-12-17,GOOGL,187.25"

OUTPUT_CSV_FILE = defaultdict(
    dict,
    {
        "AAPL": {date.fromisoformat("2026-12-15"): 226.85},
        "MSFT": {
            date.fromisoformat("2026-12-16"): 443.75,
            date.fromisoformat("2026-12-17"): 446.2,
        },
        "GOOGL": {
            date.fromisoformat("2026-12-15"): 185.3,
            date.fromisoformat("2026-12-16"): 186.45,
            date.fromisoformat("2026-12-17"): 187.25,
        },
    },
)

INVALID_CSV_FILES = [
    "",
    "date,ticker,close_price",
    "2026-11-10,GOOGL,110.1",
    "date,ticker,close_price,extra",
    "date,ticker,close_price\n2025-10-23,GOOGL,101.1\n2024-11-15,SPY,87.15,11.1",
    "date,ticker,close_price\n2025-10-23,GOOGL,121.1\n\n2024-11-15,SPY,87.15",
    "date,ticker,close_price\n2025-10-23,GOOGL,132.1\n2024-11-15,SPY,-87.15",
    "date,ticker,close_price\n23-10-2026,GOOGL,201.1\n2024-11-15,SPY,187.15",
    "date,ticker,close_price\n2026-12-20,SPY,201.1\n2026-12-20,SPY,187.15",
    "date,ticker,close_price\n2026-11-15,SPY,201.1\n2026-11-16,SPY,0.0",
]


def test_create_csv(tmp_path: Path):
    file: Path = tmp_path / "file.csv"
    file.write_text(CSV_FILE, encoding="utf-8")
    assert OUTPUT_CSV_FILE == load_csv(file)


@pytest.mark.parametrize("invalid_csv", INVALID_CSV_FILES)
def test_invalid_csv(tmp_path: Path, invalid_csv: str) -> None:
    file: Path = tmp_path / "invalid.csv"
    file.write_text(invalid_csv, encoding="utf-8")
    with pytest.raises(InvalidDataError):
        load_csv(file)


def test_invalid_path(tmp_path: Path) -> None:
    path: Path = tmp_path / "non_existent.csv"
    with pytest.raises(ApplicationError):
        load_csv(path)


def test_wrong_file_extension(tmp_path: Path) -> None:
    path: Path = tmp_path / "wrong_extension.txt"
    path.write_text(CSV_FILE, encoding="utf-8")
    with pytest.raises(ApplicationError):
        load_csv(path)
