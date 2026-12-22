"""Command-line interface for time-series forecasts."""

from __future__ import annotations

import argparse
import csv
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median

from .forecast import forecast


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Forecast numeric values from an ISO-8601 time-series CSV."
    )
    parser.add_argument("--input", "-i", type=Path, required=True, help="Input CSV path")
    parser.add_argument("--output", "-o", type=Path, help="Output CSV path")
    parser.add_argument("--date-column", default="date", help="Date column name")
    parser.add_argument("--value-column", default="value", help="Value column name")
    parser.add_argument("--horizon", type=int, default=10, help="Number of periods to forecast")
    parser.add_argument(
        "--method",
        choices=["linear", "moving_average", "naive"],
        default="linear",
    )
    parser.add_argument("--window", type=int, default=3, help="Moving-average window")
    parser.add_argument("--seasonal-period", type=int, help="Seasonal period for naive forecasts")
    return parser.parse_args()


def _parse_timestamp(value: str) -> datetime:
    return datetime.fromisoformat(value.strip().replace("Z", "+00:00"))


def _infer_cadence(timestamps: list[datetime]) -> timedelta:
    if len(timestamps) < 2:
        return timedelta(days=1)
    deltas = [
        timestamps[index] - timestamps[index - 1]
        for index in range(1, len(timestamps))
    ]
    positive_deltas = [delta for delta in deltas if delta.total_seconds() > 0]
    if not positive_deltas:
        raise ValueError("timestamps must contain at least two distinct, ascending dates")
    return median(positive_deltas)


def _format_timestamp(timestamp: datetime) -> str:
    text = timestamp.isoformat()
    if text.endswith("+00:00"):
        text = text[:-6] + "Z"
    return text


def run(args: argparse.Namespace) -> list[dict[str, str]]:
    if args.horizon < 1:
        raise ValueError("horizon must be at least 1")

    rows: list[dict[str, str]]
    with args.input.open("r", newline="", encoding="utf-8") as input_file:
        reader = csv.DictReader(input_file)
        if reader.fieldnames is None:
            raise ValueError("input CSV has no header")
        missing = {
            args.date_column,
            args.value_column,
        }.difference(reader.fieldnames)
        if missing:
            raise ValueError(f"missing input columns: {', '.join(sorted(missing))}")
        rows = list(reader)

    if not rows:
        raise ValueError("input CSV has no data rows")

    parsed_rows = []
    for row_number, row in enumerate(rows, start=2):
        try:
            timestamp = _parse_timestamp(row[args.date_column])
            value = float(row[args.value_column])
        except (TypeError, ValueError) as error:
            raise ValueError(f"invalid data on CSV row {row_number}: {error}") from error
        parsed_rows.append((timestamp, value))

    parsed_rows.sort(key=lambda item: item[0])
    timestamps = [timestamp for timestamp, _ in parsed_rows]
    values = [value for _, value in parsed_rows]
    cadence = _infer_cadence(timestamps)
    points = forecast(
        values,
        args.horizon,
        args.method,
        args.window,
        args.seasonal_period,
    )

    forecasts = []
    for point in points:
        timestamp = timestamps[-1] + cadence * point.step
        forecasts.append(
            {
                args.date_column: _format_timestamp(timestamp),
                args.value_column: str(point.value),
            }
        )

    if args.output:
        with args.output.open("w", newline="", encoding="utf-8") as output_file:
            writer = csv.DictWriter(output_file, fieldnames=[args.date_column, args.value_column])
            writer.writeheader()
            writer.writerows(forecasts)
    else:
        writer = csv.DictWriter(
            __import__("sys").stdout,
            fieldnames=[args.date_column, args.value_column],
        )
        writer.writeheader()
        writer.writerows(forecasts)

    return forecasts


def main() -> None:
    args = parse_args()
    try:
        run(args)
    except (OSError, ValueError) as error:
        raise SystemExit(f"error: {error}") from error


if __name__ == "__main__":
    main()
