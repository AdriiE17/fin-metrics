"""Metrics and reports metrics for historical asset prices."""

from dataclasses import dataclass
from datetime import date

from fin_metrics.utils.exceptions import InvalidDataError


@dataclass(frozen=True)
class MetricsReport:
    """Represents a complete report for a given historical asset prices.

    Attributes:
        ticker (str): the ticker of a company.
        last_daily_return (float): calculated using the last entry on
        the historical.
        cumulative_return (float): the cumulative return of that
        ticker.
        annualized_volatility (float): the annualized volatility of
        that ticker.
        maximum_drawdown (float): maximum drawdown from that ticker.
    """

    ticker: str
    last_daily_return: float
    cumulative_return: float
    annualized_volatility: float
    maximum_drawdown: float


def generate_report(data: dict[str, dict[date, float]], ticker: str) -> MetricsReport:
    """Generates an object containing all metrics for a given data set.

    Args:
        data (dict[str, dict[date, float]]): data set from which the
        report will be generated.
        ticker (str): the ticker from which all metrics will be
        computed.

    Returns:
        A MetricsReport object containing ticker name and the following
        metrics: daily return for the last day in data set, cumulative
        return, annualized volatility and maximum drawdown.

    """
    return MetricsReport(
        ticker,
        daily_return(data, ticker),
        cumulative_return(data, ticker),
        annualized_volatility(data, ticker),
        maximum_drawdown(data, ticker),
    )


def _get_dates(
    data: dict[str, dict[date, float]], ticker: str, min_data: int
) -> dict[date, float]:
    # Gets from data set a dict containing the dates and close prices for a given ticker.
    ticker = ticker.upper()
    if ticker not in data:
        raise InvalidDataError(f"ticker {ticker} is not in the data file.")
    dates: dict[date, float] = data[ticker]
    if len(dates) < min_data:
        raise InvalidDataError(f"there is not enough data for ticker {ticker}.")
    return dates


def daily_return(
    data: dict[str, dict[date, float]], ticker: str, day: date | None = None
) -> float:
    """Calculates the daily return for a specified ticker, data set and
    date.

    The daily return is how the close price of a company changed in
    percentage compared with the previous day. For example, if the
    close price for yesterday was 100 and today is 110, daily return
    is +10% (as 10% of 100 is 10 and 100 + 10 = 110).

    Args:
        data (dict[str, dict[date, float]]): the data set to be used.
        ticker (str): the ticker from which calculate the daily return.
        day (date): the day used calculate the daily return (so it will
        automatically check the close price from the previous day for
        doing the operation).

    Returns:
        float: the daily return for the specified ticker and day.

    Raises:
        InvalidDataError: if ticker is not in the data file or there is
        not enough data for the given ticker.
    """
    dates: dict[date, float] = _get_dates(data, ticker, min_data=2)
    sorted_dates: list[date] = sorted(dates.keys())
    if day is None:
        day = sorted_dates[-1]
    if not day in dates or sorted_dates.index(day) == 0:
        raise InvalidDataError(f"there is no data for day {day} or the previous day.")
    previous_day: date = sorted_dates[sorted_dates.index(day) - 1]
    return (dates[day] - dates[previous_day]) / dates[previous_day]


def cumulative_return(data: dict[str, dict[date, float]], ticker: str) -> float:
    """Calculates the cumulative return for a specified ticker and data
    set.

    The cumulative return is how the close price of a company changed
    in percentage compared with the first day. For example, if the
    first close price in the historical was 100 and today is 110,
    cumulative return is +10% (as 10% of 100 is 10 and 100 + 10 = 110),
    and it doesn't matter what happened in between (maybe at some point
    the close price reached 700, but in the end it went down to 110).

    Args:
        data (dict[str, dict[date, float]]): the data set to be used.
        ticker (str): the ticker from which calculate the cumulative
        return.

    Returns:
        float: the cumulative return for the specified ticker.

    Raises:
        InvalidDataError: if ticker is not in the data file or there is
        not enough data for the given ticker.
    """
    dates: dict[date, float] = _get_dates(data, ticker, min_data=2)
    sorted_dates: list[date] = sorted(dates.keys())
    return (dates[sorted_dates[-1]] - dates[sorted_dates[0]]) / dates[sorted_dates[0]]


def annualized_volatility(data: dict[str, dict[date, float]], ticker: str) -> float:
    """Calculates the annualized volatility for a specified ticker and
    data set.

    Annualized volatility measures how much the company's close price
    fluctuates on average over a year or, in other words, the pace of
    its upward and downward swings.

    Args:
        data (dict[str, dict[date, float]]): the data set to be used.
        ticker (str): the ticker from which calculate the annualized
        volatility.
    Returns:
        float: the annualized volatility for the specified ticker.
    Raises:
        InvalidDataError: if ticker is not in the data file or there is
        not enough data for the given ticker.
    """
    dates: dict[date, float] = _get_dates(data, ticker, min_data=3)
    sorted_dates: list[date] = sorted(dates.keys())
    daily_returns: list[float] = [
        (dates[day] - dates[sorted_dates[i - 1]]) / dates[sorted_dates[i - 1]]
        for i, day in enumerate(sorted_dates)
        if i > 0
    ]
    avg: float = sum(daily_returns) / len(daily_returns)
    daily_volatility: float = (
        sum((daily_return - avg) ** 2 for daily_return in daily_returns)
        / (len(daily_returns) - 1)
    ) ** 0.5
    return (252**0.5) * daily_volatility


def maximum_drawdown(data: dict[str, dict[date, float]], ticker: str) -> float:
    """Calculates the maximum drawdown for a specified ticker and
    data set.

    The maximum drawdown measures the largest percentage drop in the
    close price from a peak to a subsequent trough.

    Args:
        data (dict[str, dict[date, float]]): the data set to be used.
        ticker (str): the ticker from which calculate the maximum
        drawdown.
    Returns:
        float: the maximum draw down for the specified ticker.
    Raises:
        InvalidDataError: if ticker is not in the data file or there is
        not enough data for the given ticker.
    """
    dates: dict[date, float] = _get_dates(data, ticker, min_data=2)
    sorted_dates: list[date] = sorted(dates.keys())
    peaks: dict[date, float] = {}
    current_peak = 0.0
    for day in sorted_dates:
        current_peak = max(current_peak, dates[day])
        peaks[day] = current_peak
    return min((dates[d] - peaks[d]) / peaks[d] for d in sorted_dates)
