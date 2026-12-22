"""Read and validate a CSV file containing historical asset prices."""

import csv
from collections import defaultdict
from datetime import date
from pathlib import Path
from typing import TextIO

from fin_metrics.utils.exceptions import ApplicationError, InvalidDataError


def load_csv(path_file: Path) -> defaultdict[str, dict[date, float]]:
    """Reads a CSV file containing three columns (date, ticker, close_price)
    and generates an object representing the read data.

    Args:
        path_file (Path): the path to the CSV file.

    Returns:
        A defaultdict containing CSV file data.

    Raises:
        ApplicationError: if the file does not exists, is has not CSV extension,
        file is corrupt or the user doesn't have the right permissions.
        InvalidDataError: if the files does not have exactly the three columns
        date, ticker, close_price, or there is not any entry or the file is
        empty or there is an entry with invalid format (date not of the iso format,
        non-positive close price or repeated date for the same ticker).
    """
    if not (path_file.is_file() and path_file.suffix.lower() == ".csv"):
        raise ApplicationError("File does not exist or is not a .csv file.")
    try:
        with open(path_file, "r", encoding="utf-8", newline="") as f:
            csv_entries = process_csv(f)
    except FileNotFoundError:
        raise ApplicationError("file does not exist.")
    except PermissionError:
        raise ApplicationError("you don't have permissions for this file.")
    except UnicodeDecodeError:
        raise ApplicationError(
            "codification error. File might be a binary file or use another encoding."
        )
    return csv_entries


def process_csv(file: TextIO) -> defaultdict[str, dict[date, float]]:
    """Processes a CSV file containing three columns (date, ticker, close_price)
    and generates an object representing the read data.

    Args:
        file (TextIO): the CSV file.

    Returns:
        A defaultdict containing CSV file data.

    Raises:
        InvalidDataError: if the files does not have exactly the three columns
        date, ticker, close_price, or there is not any entry or the file is
        empty or there is an entry with invalid format (date not of the iso format,
        non-positive close price or repeated date for the same ticker).
    """
    read_file = csv.reader(file, delimiter=",")
    if next(read_file, None) != ["date", "ticker", "close_price"]:
        raise InvalidDataError(
            "invalid data. Columns do not correspond to date, ticker and close_price."
        )
    csv_entries: defaultdict[str, dict[date, float]] = defaultdict(dict)
    for entries in read_file:
        if len(entries) != 3:
            raise InvalidDataError(
                f"invalid data. Line {read_file.line_num}: there must be exactly three columns"
            )
        try:
            date_field: date = date.fromisoformat(entries[0])
            close_price_field: float = float(entries[2])
        except (ValueError, TypeError):
            raise InvalidDataError(
                f"invalid format. Line {read_file.line_num}: it must be YYYY-MM-DD,TICKER,x.x"
            )
        if close_price_field <= 0:
            raise InvalidDataError(
                f"invalid data. Line {read_file.line_num}: price must be positive."
            )
        ticker_field: str = entries[1].upper()
        if ticker_field in csv_entries and date_field in csv_entries[ticker_field]:
            raise InvalidDataError(
                f"invalid data. Line {read_file.line_num}: date was already read."
            )
        csv_entries[ticker_field][date_field] = close_price_field
    if not csv_entries:
        raise InvalidDataError("invalid data. There should be at least one entry.")
    return csv_entries
