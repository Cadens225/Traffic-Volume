"""Test daily traffic forecasts for the Okanagan Lake Bridge, then predict the days ahead."""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error

ROOT = Path(__file__).resolve().parent
YEAR_DAYS = 365.2425
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
MODEL = "LinearRegression"
WEEKDAY = "WeekdayMean"
SEASONAL = "Seasonal52Week"


def calendar_features(dates, origin):
    years = np.asarray((dates - origin).days, dtype=float) / YEAR_DAYS
    features = {"YearsSinceStart": years}
    # Monday is the reference. Each weekday coefficient measures the difference from Monday.
    for number, name in enumerate(WEEKDAYS[1:], 1):
        features[name] = (dates.dayofweek == number).astype(int)
    for harmonic in (1, 2):
        phase = 2 * np.pi * harmonic * years
        features[f"Sin{harmonic}"] = np.sin(phase)
        features[f"Cos{harmonic}"] = np.cos(phase)
    return pd.DataFrame(features, index=dates)


def baselines(train, dates):
    """Estimate each day's traffic from the weekday average and the 52-week lookup."""
    weekday_means = train.groupby(train.index.dayofweek).mean()
    weekday = weekday_means.reindex(dates.dayofweek).to_numpy()
    # Go back 52 weeks so a Friday lines up with a Friday. If that Friday is still
    # in the test period, go back another 52 weeks.
    days_ahead = (dates - train.index[-1]).days.to_numpy()
    periods_back = (days_ahead + 363) // 364
    references = dates - pd.to_timedelta(364 * periods_back, unit="D")
    lookup = train.reindex(references).to_numpy()
    seasonal = np.where(np.isnan(lookup), weekday, lookup)
    return pd.DataFrame({WEEKDAY: weekday, SEASONAL: seasonal}, index=dates)


def plot_predictions(predictions, output):
    fig, axes = plt.subplots(2, 1, figsize=(10, 6.8), layout="constrained")
    colors = {"Actual": "#243e53", MODEL: "#bd532e"}
    legends = {"Actual": "Observed", MODEL: "Linear regression"}
    daily = predictions[list(colors)].asfreq("D")
    panels = [
        (axes[0], daily.rolling(7, min_periods=7).mean(), "Holdout period · trailing 7-day mean"),
        (axes[1], daily.tail(42), "Final six weeks · daily counts"),
    ]
    for ax, series, title in panels:
        for name in colors:
            ax.plot(series.index, series[name], color=colors[name], label=legends[name],
                    ls="-" if name == "Actual" else "--", lw=1.8)
        ax.set_title(title, loc="left", fontsize=12)
        ax.set_ylabel("Vehicles / day")
        ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value / 1000:g}k"))
        locator = mdates.AutoDateLocator(minticks=4, maxticks=8)
        ax.xaxis.set_major_locator(locator)
        ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))
        ax.grid(axis="y", alpha=0.2)
        ax.spines[["top", "right"]].set_visible(False)
        ax.margins(x=0.01)
    axes[0].legend(frameon=False, ncol=2)
    fig.suptitle("Daily traffic across Okanagan Lake Bridge", fontsize=16)
    fig.savefig(output, dpi=150)
    plt.close(fig)


def run(merged_path, output_dir, forecast_days=365):
    if forecast_days < 1:
        raise ValueError("Forecast horizon must be at least one day")
    frame = pd.read_csv(merged_path, usecols=["Date", "Volume"], parse_dates=["Date"])
    counts = frame.set_index("Date")["Volume"].sort_index()
    if (not isinstance(counts.index, pd.DatetimeIndex) or counts.index.hasnans
            or not counts.index.is_unique or not np.isfinite(counts).all() or (counts < 0).any()):
        raise ValueError("Expected one finite nonnegative traffic volume per valid date")
    split = int(0.8 * len(counts))
    train, test = counts.iloc[:split], counts.iloc[split:]
    if len(test) < 2 or train.index.dayofweek.nunique() != 7:
        raise ValueError("Need training observations for each weekday and at least two test days")

    features = calendar_features(counts.index, counts.index[0])
    model = LinearRegression().fit(features.loc[train.index], train)
    predictions = baselines(train, test.index)
    predictions.insert(0, "Actual", test)
    predictions.insert(1, MODEL, model.predict(features.loc[test.index]))
    metrics = []
    for name in (MODEL, WEEKDAY, SEASONAL):
        predicted = predictions[name]
        metrics.append({
            "Model": name, "TestDays": len(test),
            "MAE": mean_absolute_error(test, predicted),
            "RMSE": root_mean_squared_error(test, predicted),
            "R2": r2_score(test, predicted),
            "MeanError": (predicted - test).mean(),
        })
    scores = pd.DataFrame(metrics)
    output_dir.mkdir(parents=True, exist_ok=True)
    scores.to_csv(output_dir / "metrics.csv", index=False, float_format="%.6f")
    predictions.to_csv(output_dir / "test_predictions.csv", float_format="%.6f")
    plot_predictions(predictions, output_dir / "test_predictions.png")

    # The test is over. We can now use those counts to forecast beyond the last report.
    model.fit(features, counts)
    future_dates = pd.date_range(counts.index[-1] + pd.Timedelta(days=1),
                                 periods=forecast_days, name="Date")
    future = model.predict(calendar_features(future_dates, counts.index[0]))
    pd.Series(future, index=future_dates, name="PredictedVolume").to_csv(
        output_dir / "forecast.csv", float_format="%.6f")
    print(f"Train: {train.index[0]:%Y-%m-%d} to {train.index[-1]:%Y-%m-%d} ({len(train)} days)")
    print(f"Test:  {test.index[0]:%Y-%m-%d} to {test.index[-1]:%Y-%m-%d} ({len(test)} days)")
    print(scores.round(3).to_string(index=False))
    print(f"Saved {forecast_days} daily predictions to {output_dir / 'forecast.csv'} "
          f"({future_dates[0]:%Y-%m-%d} to {future_dates[-1]:%Y-%m-%d}).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--forecast-days", default=365, type=int,
                        help="How many days to predict after the last traffic count (default: 365)")
    args = parser.parse_args()
    run(ROOT / "data/merged_data.csv", ROOT / "results", args.forecast_days)
