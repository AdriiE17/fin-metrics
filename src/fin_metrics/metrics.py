from datetime import date

from fin_metrics.utils.exceptions import InvalidDataError


def _get_dates(data: dict[str, dict[date, float]], ticker: str, min_data: int) -> dict[date, float]:
    ticker = ticker.upper()
    if ticker not in data:
        raise InvalidDataError(f"ticker {ticker} is not in the data file.")
    dates: dict[date, float] = data[ticker]
    if len(dates) < min_data:
        raise InvalidDataError(f"there is not enough data for ticker {ticker}.")
    return dates


def daily_return(data: dict[str, dict[date, float]], ticker: str, day: date | None = None)  -> float:
    if day is None:
        day = date.today()
    dates: dict[date, float] = _get_dates(data, ticker, min_data=2)
    sorted_dates: list[date] = sorted(dates.keys())
    if not day in dates or sorted_dates.index(day) == 0:
        raise InvalidDataError(f"there is no data for day {day} or the previous day.")
    previous_day: date = sorted_dates[sorted_dates.index(day) - 1]
    return (dates[day] - dates[previous_day]) / dates[previous_day]


def cumulative_return(data: dict[str, dict[date, float]], ticker: str) -> float:
    dates: dict[date, float] = _get_dates(data, ticker, min_data=2)
    sorted_dates: list[date] = sorted(dates.keys())
    return (dates[sorted_dates[-1]] - dates[sorted_dates[0]]) / dates[sorted_dates[0]]
   

def annualized_volatility(data: dict[str, dict[date, float]], ticker: str) -> float:
    dates: dict[date, float] = _get_dates(data, ticker, min_data=3)
    sorted_dates: list[date] = sorted(dates.keys())
    daily_returns: list[float] = [(dates[day] - dates[sorted_dates[i - 1]]) / dates[sorted_dates[i - 1]] for i, day in enumerate(sorted_dates) if i > 0]
    avg: float = sum(daily_returns) / len(daily_returns)
    daily_volatility: float = (sum((daily_return - avg) ** 2 for daily_return in daily_returns) / (len(daily_returns) - 1) ) ** 0.5
    return (252 ** 0.5) * daily_volatility


def maximum_drawdown(data: dict[str, dict[date, float]], ticker: str) -> float:
    dates: dict[date, float] = _get_dates(data, ticker, min_data=2)
    sorted_dates: list[date] = sorted(dates.keys())
    peaks: dict[date, float] = {}
    current_peak = 0.0
    for day in sorted_dates:
        current_peak = max(current_peak, dates[day])
        peaks[day] = current_peak
    return min((dates[d] - peaks[d]) / peaks[d] for d in sorted_dates)
