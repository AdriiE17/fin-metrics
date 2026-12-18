from datetime import date
from typing import NamedTuple


class PriceRecord(NamedTuple):
    date: date
    ticker: str
    close_price: float
