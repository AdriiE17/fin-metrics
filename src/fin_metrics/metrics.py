from datetime import date
from datetime import timedelta
from collections import defaultdict

from fin_metrics.utils.exceptions import InvalidDataError


def daily_return(data: defaultdict[str, dict[date, float]], ticker: str, day: date = date.today())  -> float:
    dates: dict[date, float] = data[ticker.upper()]
    previous_day: date = day - timedelta(days = 1)
    if not day in dates or not previous_day in dates:
        raise InvalidDataError(f"there is no data for day {day} or the previous day.")
    return (dates[day] - dates[previous_day]) / dates[previous_day]

def cumulative_return(data: defaultdict[str, dict[date, float]], ticker: str) -> float:
    dates: dict[date, float] = data[ticker.upper()]
    sorted_dates: list[date] = sorted(data[ticker.upper()].keys())
    return (dates[sorted_dates[-1]] - dates[sorted_dates[0]]) / dates[sorted_dates[0]]
    
