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
    sorted_dates: list[date] = sorted(dates.keys())
    return (dates[sorted_dates[-1]] - dates[sorted_dates[0]]) / dates[sorted_dates[0]]
   
def annualized_volatility(data: defaultdict[str, dict[date, float]], ticker: str):
    dates: dict[date, float] = data[ticker.upper()]
    sorted_dates: list[date] = sorted(dates.keys(), reverse=True)
    sorted_dates.pop()
    daily_returns: set[float] = {daily_return(data, ticker, day) for day in sorted_dates}
    avg: float = sum(daily_returns) / len(daily_returns)
    daily_volatility: float = (sum((daily_return - avg) ** 2 for daily_return in daily_returns) / (len(daily_returns) - 1) ) ** 0.5
    return (252 ** 0.5) * daily_volatility
