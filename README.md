# Financial Metrics
CLI tool and Python library for quantitative financial risk and performance analysis.

## Table of contents
* [Installation](#installation)
* [Usage](#usage)
* [Metrics](#metrics)
* [Testing](#testing)

## Installation

First make sure you have installed [uv](https://docs.astral.sh/uv/).
Install the CLI tool using
```bash
uv tool install git+https://github.com/AdriiE17/fin-metrics.git
```

Or you can just add the module if you're using uv on your project with
```bash
uv add git+https://github.com/AdriiE17/fin-metrics.git
```

## Usage
You first need a CSV file containing exactly three fields: `date,ticker,close_price`. Here is an example of a valid file
```csv
date,ticker,close_price
2026-12-19,TCK1,170.11
2026-12-20,TCK1,172.76
2026-12-21,TCK1,171.37
2026-12-19,TCK2,71.97
2026-12-20,TCK2,74.12
2026-12-21,TCK2,79.77
```
### CLI tool
Run
```bash
fin-metrics data.csv
```
and a table will be shown with all metrics for each ticker.

### Library
Here is an example code using the library
```python
from fin_metrics.loader import load_csv
from fin_metrics.metrics import generate_report
from pathlib import Path

file = Path("data.csv")
report = generate_report(load_csv(file), "TCK1")
print("-- Metrics Report for TCK1 --")
print("Last daily return: ", report.last_daily_return)
print("Cumulative return", report.cumulative_return)
print("Annualized Volatility", report.annualized_volatility)
print("Maximum drawdown", report.maximum_drawdown)
```

## Metrics
The tool is capable of calculating four metrics.

### Daily Return
The daily return is how the close price of a company changed in
percentage compared with the previous day. For example, if the
close price for yesterday was 100 and today is 110, daily return
is +10% (as 10% of 100 is 10 and 100 + 10 = 110).

The formula for calculating the daily return is
```math
r_{t} = \frac{P_{t} - P_{t-1}}{P_{t-1}}
```

where $t$ is a day and $P_{t}$ is the close price for that day.

### Cumulative Return
The cumulative return is how the close price of a company changed
in percentage compared with the first day. For example, if the
first close price in the historical was 100 and today is 110,
cumulative return is +10% (as 10% of 100 is 10 and 100 + 10 = 110),
and it doesn't matter what happened in between (maybe at some point
the close price reached 700, but in the end it went down to 110).

The formula for calculating the cumulative return is
```math
R_{t} = \frac{P_{t} - P_{0}}{P_{0}}
```

where $t$ is a day and $P_{t}$ is the close price for that day.

### Annualized Volatility
Annualized volatility measures how much the company's close price
fluctuates on average over a year or, in other words, the pace of
its upward and downward swings.

A high value indicates strong fluctuations (either upwards or
downwards) and a low value indicates more stability.

It is obtained doing
```math
\sigma_{yearly} = \sigma_{daily} \sqrt{252}
```

where
```math
\sigma_{daily} = \sqrt{\frac{1}{n - 1} \sum_{t = 1}^{n}{(r_{t} - \overline{r})^2}}
```

### Maximum Drawdown
The maximum drawdown measures the largest percentage drop in the
close price from a peak to a subsequent trough.

For obtaining the maximum drawdown we first find, for each day $t$
```math
Peak_{t} = \max_{0 \leq i \leq t}(P_{i}) \quad \forall t
```

then calculate all drawdowns (percentage falls):
```math
DD_{t} = \frac{P_{t} - Peak_{t}}{Peak_{t}} \quad \forall t
```

and finally the maximum drawdown is
```math
MDD = \min_{0 \leq t \leq n}(DD_{t})
```

Notice we are using the convention that $MDD \leq 0$.

We calculate it this way instead of taking the highest and lowest
close price and then checking the percentage fall precisely because
we want to find out the largest percentage drop in the close price,
not the largest close price drop.

## Testing
For types and format checking use
```bash
uv run mypy .
uv run ruff check .
```
And for tests run
```bash
uv run pytest
```
which will run all unit tests in `/tests`.

