import pytest

from time_series_forecast.forecast import forecast


def test_linear_forecast_grows_by_trend():
    points = forecast([1, 2, 3, 4], horizon=3, method="linear")

    assert [point.value for point in points] == pytest.approx([5, 6, 7])


def test_moving_average_forecast():
    points = forecast([1, 2, 3, 4], horizon=2, method="moving_average", window=3)

    assert [point.value for point in points] == pytest.approx([3, 10 / 3])


def test_naive_forecast_is_repeat_last_value():
    points = forecast([10, 12, 14], horizon=3, method="naive")

    assert [point.value for point in points] == [14, 14, 14]


def test_seasonal_naive_forecast():
    points = forecast([10, 20, 30, 40], horizon=4, method="naive", seasonal_period=2)

    assert [point.value for point in points] == [30, 40, 30, 40]


def test_empty_input_is_rejected():
    with pytest.raises(ValueError, match="must not be empty"):
        forecast([], horizon=3)
