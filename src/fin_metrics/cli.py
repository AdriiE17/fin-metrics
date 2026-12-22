"""Prints a table on CLI containing all reports for a data set."""

from datetime import date

from rich import box
from rich.console import Console
from rich.table import Table

from fin_metrics.metrics import MetricsReport, generate_report


def print_reports(data: dict[str, dict[date, float]], console: Console) -> None:
    """Prints a table on CLI containing the reports for each ticker on
    a data set.

    Args:
        data (dict[str, dict[date, float]])): the data set containing
        all data for each ticker, and its close prices for a set of
        dates.

        console (Console): object from rich library used to print the
        table.
    """
    table = Table(
        title="Metrics Report", box=box.ROUNDED, header_style="bold cyan", style="dim"
    )

    table.add_column("Ticker", no_wrap=True, style="bold white")
    table.add_column("Last daily return", justify="center")
    table.add_column("Cumulative return", justify="center")
    table.add_column("Annualized volatility", justify="center", style="yellow")
    table.add_column("Maximum drawdown", justify="center", style="red")

    for ticker in data:
        report: MetricsReport = generate_report(data, ticker)
        day_return_color = "green" if report.last_daily_return >= 0 else "red"
        cumulative_return_color = "green" if report.cumulative_return >= 0 else "red"
        table.add_row(
            report.ticker,
            f"[{day_return_color}]{report.last_daily_return * 100:.2f}%[/{day_return_color}]",
            f"[{cumulative_return_color}]{report.cumulative_return * 100:.2f}%[/{cumulative_return_color}]",
            f"{report.annualized_volatility * 100:.2f}%",
            f"{report.maximum_drawdown * 100:.2f}%",
        )
    console.print(table)
