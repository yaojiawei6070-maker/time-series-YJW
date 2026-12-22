"""Core time-series forecasting functions."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
from statistics import fmean


@dataclass(frozen=True)
class ForecastPoint:
    step: int
    value: float


def _linear_trend(values: list[float]) -> list[float]:
    n = len(values)
    if n == 1:
        return [values[0]]

    x_mean = (n - 1) / 2
    y_mean = fmean(values)
    denominator = sum((x - x_mean) ** 2 for x in range(n))
    slope = sum(
        (x - x_mean) * (value - y_mean)
        for x, value in enumerate(values)
    ) / denominator
    intercept = y_mean - slope * x_mean
    return [intercept + slope * x for x in range(n)]


def forecast(
    values: list[float],
    horizon: int,
    method: str = "linear",
    window: int = 3,
    seasonal_period: int | None = None,
) -> list[ForecastPoint]:
    """Forecast future values.

    Supported methods are ``linear``, ``moving_average``, and ``naive``.
    """
    if not values:
        raise ValueError("values must not be empty")
    if not all(isinstance(value, (int, float)) for value in values):
        raise TypeError("all values must be numeric")
    if any(value != value for value in values):
        raise ValueError("values must not contain NaN")
    if horizon < 1:
        raise ValueError("horizon must be at least 1")

    numeric_values = [float(value) for value in values]

    if seasonal_period is not None:
        if seasonal_period < 1:
            raise ValueError("seasonal_period must be at least 1")
        if len(numeric_values) < seasonal_period:
            raise ValueError("seasonal_period must not exceed the number of values")

    if method == "linear":
        _, step_predictions = _linear_forecast(numeric_values, horizon)
        predictions = step_predictions
    elif method == "moving_average":
        if window < 1:
            raise ValueError("window must be at least 1")
        window = min(window, len(numeric_values))
        predictions = []
        working = numeric_values.copy()
        for _ in range(horizon):
            prediction = fmean(working[-window:])
            predictions.append(prediction)
            working.append(prediction)
    elif method == "naive":
        predictions = []
        for step in range(horizon):
            if seasonal_period is None:
                predictions.append(numeric_values[-1])
            else:
                lag_index = len(numeric_values) - seasonal_period + (step % seasonal_period)
                predictions.append(numeric_values[lag_index])
    else:
        raise ValueError(f"unsupported method: {method}")

    return [
        ForecastPoint(step=step, value=value)
        for step, value in enumerate(predictions, start=1)
    ]


def _linear_forecast(values: list[float], horizon: int) -> tuple[float, list[float]]:
    fitted = _linear_trend(values)
    n = len(values)
    x_mean = (n - 1) / 2
    y_mean = fmean(values)
    denominator = sum((x - x_mean) ** 2 for x in range(n))
    slope = 0.0 if denominator == 0 else sum(
        (x - x_mean) * (value - y_mean)
        for x, value in enumerate(values)
    ) / denominator
    intercept = y_mean - slope * x_mean
    predictions = [intercept + slope * (n - 1 + step) for step in range(1, horizon + 1)]
    return fitted[-1], predictions
