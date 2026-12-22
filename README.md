# Time-Series Forecast

A dependency-free Python CLI for forecasting time-series values from CSV data.

## Features

- Linear trend forecasts
- Moving-average forecasts
- Naive (last-value) forecasts
- Automatic daily or timed cadence detection
- Optional seasonal-period adjustment
- CSV input and CSV output

## Installation

```bash
python -m pip install -e .
```

## Usage

```bash
python -m time_series_forecast \
  --input data.csv \
  --date-column date \
  --value-column value \
  --horizon 12 \
  --method linear \
  --output forecasts.csv
```

The input CSV must contain a date column and a numeric value column. Dates must be ISO-8601 strings.

Example with a moving average:

```bash
python -m time_series_forecast --input sample.csv --horizon 5 --method moving_average --window 4
```

Example with weekly seasonality:

```bash
python -m time_series_forecast --input sample.csv --horizon 7 --method naive --seasonal-period 7
```

## Run tests

```bash
python -m pip install pytest
pytest
```
