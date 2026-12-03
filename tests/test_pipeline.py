import unittest

import pandas as pd

import data_combine as merge
from traffic_volume import baselines, SEASONAL, WEEKDAY


class PipelineChecks(unittest.TestCase):
    def test_road_total_uses_both_directions_once(self):
        report = next((merge.ROOT / "data/raw").glob("*NN1-2024.csv"))
        _, records = merge.read_report(report)
        self.assertEqual(len(records), 31)
        self.assertEqual(records[pd.Timestamp("2024-01-01").date()], 29962)

    def test_partial_hours_are_excluded(self):
        report = next((merge.ROOT / "data/raw").glob("*NY2-2022.csv"))
        _, records = merge.read_report(report)
        self.assertIsNone(records[pd.Timestamp("2022-02-15").date()])

    def test_seasonal_lookup_stays_before_forecast_origin(self):
        dates = pd.date_range("2023-01-01", periods=364)
        train = pd.Series(range(len(dates)), index=dates, dtype=float)
        missing = dates[10]
        train = train.drop(missing)
        targets = pd.DatetimeIndex([dates[0] + pd.Timedelta(days=364),
                                    dates[0] + pd.Timedelta(days=728),
                                    missing + pd.Timedelta(days=364)])
        result = baselines(train, targets)
        self.assertEqual(result[SEASONAL].iloc[0], train.iloc[0])
        self.assertEqual(result[SEASONAL].iloc[1], train.iloc[0])
        self.assertEqual(result[SEASONAL].iloc[2], result[WEEKDAY].iloc[2])


if __name__ == "__main__":
    unittest.main()
