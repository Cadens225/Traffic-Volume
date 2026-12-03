# Okanagan Lake Bridge Traffic Volume Prediction

How accurately can we forecast the number of vehicles crossing Okanagan Lake Bridge each day using only the calendar and past traffic counts? This project uses ordinary least squares to forecast daily two-way traffic on Highway 97 in Kelowna, British Columbia. It compares the regression with two benchmarks that can issue predictions from the same date.

On 529 held-out days, linear regression missed the observed count by **2,773 vehicles per day** on average. Looking up the same weekday 52 weeks earlier achieved the lowest average absolute error, **2,269 vehicles per day**.

![Observed traffic and linear regression forecasts on the holdout, shown as weekly means and daily counts](results/test_predictions.png)

## Run the project

Use Python 3.12. The repository includes the raw reports, so you can reproduce the experiment offline after installing the dependencies. Run these commands from the repository root. An isolated virtual environment is recommended.

```bash
python -m pip install -r requirements.txt
python data_combine.py
python traffic_volume.py
```

The first script rebuilds the daily table and the list of excluded dates. The second prints test scores and saves the predictions, figure, and forward forecast. To change the forward horizon, run `python traffic_volume.py --forecast-days 30`. The default is 365 days. Run `python -m unittest discover -s tests` for the data and forecast checks.

## Data and quality control

The B.C. Ministry of Transportation and Infrastructure monitors station **P-25-1NS** at the south end of the bridge. This snapshot contains 89 monthly hourly-volume CSV reports from January 2019 through September 2026. To obtain another month, select **Monthly - Vol. by Hr.** on the station page, choose a year and month, and download the CSV into `data/raw/`. Then run both scripts again. [TRADAS station page](https://tradas.th.gov.bc.ca/tradas.asp?loc=P-25-1NS)

Each report contains separate pages for the entire road, directions, and lanes. The merge reads every **Road** page, including continuations. A day is accepted when it has 24 numeric hourly counts and their sum matches the published road total. This gives one observation per date across both directions. Duplicate records must agree. A conflicting total or unexpected report layout stops the merge for inspection.

| Coverage in the source snapshot | Days |
| --- | ---: |
| Calendar days from January 1, 2019 through September 30, 2026 | 2,830 |
| Complete daily road totals used | 2,644 |
| No monthly report in the snapshot (April–July 2019) | 122 |
| Report available, daily road row absent | 38 |
| Daily row present, hourly coverage incomplete | 26 |

The merged table contains `Date` (local report date, YYYY-MM-DD) and `Volume` (vehicle crossings per day). Missing observations are omitted. Source file names and the original hourly values are preserved. [Raw reports](data/raw/) · [Daily totals](data/merged_data.csv) · [Excluded dates and reasons](results/excluded_dates.csv)

## Method

1. **Split by date.** The earliest 2,115 complete days (January 1, 2019–April 16, 2025) form the training set. The final 529 complete days (April 17, 2025–September 30, 2026) form the test set. This implements the project's 80/20 split in chronological order.
2. **Fit the regression.** Scikit-learn's `LinearRegression` fits an intercept, a linear time trend, six weekday indicators (Monday is the reference), and sine/cosine pairs for one and two cycles per year. Time is measured in years of 365.2425 days from the first observation. Every feature can be computed for any future date.
3. **Compare forecasts made at the same cutoff.** The weekday-mean benchmark uses the training mean for each weekday. The 52-week benchmark uses the count 364 days before the target, stepping back another 364 days if necessary to stay within training. A missing reference date falls back to the training weekday mean. None of the models sees any test-period counts when issuing predictions.
4. **Forecast beyond the snapshot.** After scoring the holdout, the script refits the regression on all 2,644 observed days and estimates daily volumes for October 1, 2026–September 30, 2027. These are projections from the last data date. Only the earlier held-out predictions receive accuracy scores.

## Results and interpretation

| Model | MAE (vehicles/day) | RMSE (vehicles/day) | R² | Mean error (predicted − observed) |
| --- | ---: | ---: | ---: | ---: |
| Linear regression | 2,773 | 4,346 | 0.729 | +159 |
| Training weekday mean | 6,651 | 7,901 | 0.103 | −4,935 |
| Same weekday 52 weeks earlier | **2,269** | **4,168** | **0.751** | −706 |

MAE gives the typical size of an error in traffic-count units as an arithmetic mean. RMSE gives larger misses more weight. R² compares squared error with variation around the test-set mean. Positive mean error indicates overprediction.

- Adding a time trend and seasonal terms reduced MAE by **58.3%** relative to the weekday mean. The 52-week benchmark still made smaller absolute errors on average, by about **504 vehicles per day** compared with regression.
- Observed traffic averaged **65,144** vehicles on weekdays and **53,711** on weekends during the holdout. The final six weeks in the chart show how well the model captures the weekday/weekend pattern.
- The largest absolute regression error occurred on **December 25, 2025**. The bridge recorded **29,120** vehicles and the regression predicted **58,007**. The model assigns that date the regular Thursday effect and seasonal terms. It has no holiday, weather, closure, or event inputs.

The scores describe one station and one historical holdout. The chart's top panel smooths complete seven-day windows for readability. All metrics use the original daily observations. [Full metrics](results/metrics.csv) · [Predictions for each test day](results/test_predictions.csv)

## Repository guide

| Path | Contents |
| --- | --- |
| [data/raw/](data/raw/) | Original TRADAS monthly reports |
| [data_combine.py](data_combine.py) | Road-page parsing, hourly checks, daily merge, and exclusions |
| [data/merged_data.csv](data/merged_data.csv) | Clean date and daily volume pairs used by the model |
| [traffic_volume.py](traffic_volume.py) | Feature construction, model fitting, benchmarks, scoring, plot, and forward forecast |
| [requirements.txt](requirements.txt) | Package versions used for the reported run |
| [results/](results/) | Metrics, day-level test predictions, comparison figure, excluded-date log, and [365-day forecast](results/forecast.csv) |
| [tests/test_pipeline.py](tests/test_pipeline.py) | Checks for real report parsing and the fixed-origin benchmark |
