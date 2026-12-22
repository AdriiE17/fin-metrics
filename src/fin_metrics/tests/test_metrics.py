"""Unit tests for financial calculation functions."""

from collections import defaultdict
from datetime import date

import pytest

from fin_metrics.metrics import (
    MetricsReport,
    annualized_volatility,
    cumulative_return,
    daily_return,
    generate_report,
    maximum_drawdown,
)
from fin_metrics.utils.exceptions import InvalidDataError

DATA = defaultdict(
    dict,
    {
        "GOOGL": {
            date.fromisoformat("2026-10-11"): 100.0,
            date.fromisoformat("2026-10-12"): 110.0,
            date.fromisoformat("2026-10-13"): 99.0,
        },
        "SPY": {
            date.fromisoformat("2026-12-15"): 92.0,
            date.fromisoformat("2026-12-16"): 110.4,
            date.fromisoformat("2026-12-17"): 99.36,
        },
        "AAPL": {date.fromisoformat("2026-12-16"): 22.1},
        "MSFT": {
            date.fromisoformat("2026-12-15"): 100.0,
            date.fromisoformat("2026-12-16"): 110.0,
        },
        "AMZN": {
            date.fromisoformat("2026-10-11"): 100.0,
            date.fromisoformat("2026-10-12"): 110.0,
            date.fromisoformat("2026-10-13"): 120.0,
        },
    },
)


class TestMetrics:
    @pytest.mark.parametrize(
        "ticker,day,expected",
        [
            ("GOOGL", None, -0.1),
            ("SPY", date.fromisoformat("2026-12-16"), 0.2),
            ("MSFT", None, 0.1),
        ],
    )
    def test_daily_return(self, ticker: str, day: date, expected: float) -> None:
        assert expected == pytest.approx(daily_return(DATA, ticker, day))

    @pytest.mark.parametrize(
        "ticker,expected", [("GOOGL", -0.01), ("SPY", 0.08), ("MSFT", 0.1)]
    )
    def test_cumulative_return(self, ticker: str, expected: float) -> None:
        assert expected == pytest.approx(cumulative_return(DATA, ticker))

    @pytest.mark.parametrize(
        "ticker,expected",
        [("GOOGL", (0.02 * 252) ** 0.5), ("SPY", (0.045 * 252) ** 0.5)],
    )
    def test_annualized_volatility(self, ticker: str, expected: float) -> None:
        assert expected == pytest.approx(annualized_volatility(DATA, ticker))

    @pytest.mark.parametrize(
        "ticker,expected", [("GOOGL", -0.1), ("SPY", -0.1), ("AMZN", 0.0)]
    )
    def test_maximum_drawdown(self, ticker: str, expected: float) -> None:
        assert expected == pytest.approx(maximum_drawdown(DATA, ticker))

    @pytest.mark.parametrize(
        "ticker,day",
        [
            ("GOOGL", date.fromisoformat("2010-10-12")),
            ("GOOGL", date.fromisoformat("2026-10-11")),
            ("AAPL", None),
            ("NVDA", None),
        ],
    )
    def test_invalid_daily_return(self, ticker: str, day: date) -> None:
        with pytest.raises(InvalidDataError):
            daily_return(DATA, ticker, day)

    @pytest.mark.parametrize("ticker", ["AAPL", "NVDA"])
    def test_invalid_cumulative_return(self, ticker: str) -> None:
        with pytest.raises(InvalidDataError):
            cumulative_return(DATA, ticker)

    @pytest.mark.parametrize("ticker", ["AAPL", "NVDA", "MSFT"])
    def test_invalid_annualized_volatility(self, ticker: str) -> None:
        with pytest.raises(InvalidDataError):
            annualized_volatility(DATA, ticker)

    @pytest.mark.parametrize("ticker", ["AAPL", "NVDA"])
    def test_invalid_maximum_drawdown(self, ticker: str) -> None:
        with pytest.raises(InvalidDataError):
            maximum_drawdown(DATA, ticker)

    @pytest.mark.parametrize(
        "ticker,expected",
        [
            ("GOOGL", (-0.1, -0.01, (0.02 * 252) ** 0.5, -0.1)),
            ("SPY", (-0.1, 0.08, (0.045 * 252) ** 0.5, -0.1)),
        ],
    )
    def test_generate_report(self, ticker, expected) -> None:
        result: MetricsReport = generate_report(DATA, ticker)
        expected_result: MetricsReport = MetricsReport(ticker, *expected)
        assert (
            expected_result.ticker == result.ticker
            and expected_result.last_daily_return
            == pytest.approx(result.last_daily_return)
            and expected_result.cumulative_return
            == pytest.approx(result.cumulative_return)
            and expected_result.annualized_volatility
            == pytest.approx(result.annualized_volatility)
            and expected_result.maximum_drawdown
            == pytest.approx(result.maximum_drawdown)
        )
