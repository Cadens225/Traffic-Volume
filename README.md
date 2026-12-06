# Daily traffic on the Okanagan Lake Bridge

For our ENGR 418 project, we used linear regression to predict how many vehicles cross the Okanagan Lake Bridge in Kelowna each day. We also tried a simple way to make the same forecast. For a Thursday in July, for example, how close would we get by using the traffic count from the Thursday 52 weeks earlier?

## Getting one count per day

We used 89 monthly traffic reports from station P-25-1NS on Highway 97. The reports cover January 2019 through September 2026, with some gaps. Each report lists counts for individual lanes, each direction and the whole road. The **Road** section already includes both directions, so we used that section alone to avoid counting the same vehicles twice. [TRADAS station page](https://tradas.th.gov.bc.ca/tradas.asp?loc=P-25-1NS)

We kept a day if all 24 hourly counts were present and added up to the published daily total. That gave us **2,644 days** to work with. Four missing reports (April through July 2019) account for 122 missing days. We dropped another 38 dates with no road count and 26 with incomplete hourly counts. [Daily counts](data/merged_data.csv) · [Excluded dates](results/excluded_dates.csv)

## How we tested the forecast

We trained on the first 2,115 days, up to April 16, 2025. We saved the last 529 days for testing, from April 17, 2025 through September 30, 2026. Keeping the dates in order let us test what we could have predicted on April 16 using the records available that day.

The regression uses the day of the week, the time since the first observation and two pairs of sine and cosine terms for seasonal changes over the year. We compared it with two forecasts we could make from the same data. The first uses the average training count for that weekday. The second looks back 52 weeks, which keeps the weekday the same. If that date still falls in the test period, we go back another 52 weeks. If the earlier count is missing, we use the weekday average.

## What we found

| Forecast | MAE (vehicles/day) | RMSE (vehicles/day) | R² | Mean error (predicted − observed, vehicles/day) |
| --- | ---: | ---: | ---: | ---: |
| Weekday average | 6,651 | 7,901 | 0.103 | −4,935 |
| Linear regression | 2,773 | 4,346 | 0.729 | +159 |
| Same weekday 52 weeks earlier | 2,269 | 4,168 | 0.751 | −706 |

The regression picked up the usual drop in weekend traffic. It was off by 2,773 vehicles per day on average, compared with 6,651 for the weekday average. The 52-week lookup did best on this test, beating the regression by about 504 vehicles per day in mean absolute error.

![Observed and predicted bridge traffic, with a seven-day average for the full test period and daily counts for the final six weeks](results/test_predictions.png)

Our biggest regression error was Christmas Day 2025. The model predicted 58,007 crossings for that Thursday, but the station recorded 29,120. The model treats Christmas like any other Thursday at that time of year. A holiday indicator would be worth testing. [Daily test predictions](results/test_predictions.csv) · [Full scores](results/metrics.csv)

After testing, we fitted the regression again using all 2,644 days to forecast October 1, 2026 through September 30, 2027. The scores above come from the earlier 529 days for which we had actual traffic counts. [365-day forecast](results/forecast.csv)

## Running the project

We used Python 3.12. From the repository root, run

```bash
python -m pip install -r requirements.txt
python data_combine.py
python traffic_volume.py
```

`data_combine.py` reads the monthly reports in `data/raw/` and writes one row per day with `Date` and `Volume`. To add a month, download the **Monthly - Vol. by Hr.** CSV from the station page and put it in that folder before running the scripts.

`traffic_volume.py` writes the test scores, predictions, plot and forecast to `results/`. The default forecast is 365 days. For a shorter run, use `python traffic_volume.py --forecast-days 30`. To run the checks for report parsing and the 52-week lookup, use `python -m unittest discover -s tests`.
