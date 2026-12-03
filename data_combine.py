"""Combine TRADAS monthly hourly reports into validated daily bridge totals."""

import csv
import re
from datetime import date, datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
HOURS = [f"{hour:02}:00" for hour in range(24)]
STATION = "Okanagan Lake Bridge P-25-1NS"
COUNT = re.compile(r"(?:\d+|\d{1,3}(?:,\d{3})+)")


def read_report(path):
    """Read all Road pages, including continuations. Ignore direction and lane pages."""
    period = None
    records = {}
    road = station_verified = hours_verified = False
    with path.open(encoding="utf-8-sig", newline="") as source:
        for line, row in enumerate(csv.reader(source), 1):
            cells = [cell.strip() for cell in row if cell.strip()]
            if not cells:
                continue
            first = cells[0]
            if any("Monthly Hourly Volume for" in cell for cell in cells):
                road = first == "Road"
                station_verified = hours_verified = False
                if road:
                    month = datetime.strptime(cells[-1], "%B %Y").date().replace(day=1)
                    if period is not None and month != period:
                        raise ValueError(f"{path.name}:{line} contains mixed reporting months")
                    period = month
                continue
            if not road:
                continue
            if first == "Site names:":
                station_verified = any(cell.startswith(STATION + " - ") for cell in cells)
                if not station_verified:
                    raise ValueError(f"{path.name}:{line} has an unexpected station")
            elif first == "00:00":
                hours_verified = cells == HOURS + ["Total"]
                if not hours_verified:
                    raise ValueError(f"{path.name}:{line} has an unexpected hourly layout")
            elif re.fullmatch(r"\d{1,2}", first):
                if not (station_verified and hours_verified):
                    raise ValueError(f"{path.name}:{line} has an unverified data row")
                day = date(period.year, period.month, int(first))
                # The export inserts blank spacer columns. A full row contains
                # the day, 24 integer counts and the published daily total.
                counts = cells[1:]
                if not all(COUNT.fullmatch(cell) for cell in counts) or len(counts) > 25:
                    raise ValueError(f"{path.name}:{line} has an invalid count")
                values = [int(cell.replace(",", "")) for cell in counts]
                total = None
                if len(values) == 25:
                    if sum(values[:24]) != values[-1]:
                        raise ValueError(f"{path.name}:{line} hourly sum disagrees with Road total")
                    total = values[-1]
                if day in records and records[day] != total:
                    raise ValueError(f"{path.name}:{line} conflicting totals for {day}")
                records[day] = total
    if period is None or not records:
        raise ValueError(f"{path.name} contains no Road dates for the bridge")
    return period, records


def combine(raw_dir, merged_path, exclusions_path):
    reports = sorted(raw_dir.glob("*.csv"))
    if not reports:
        raise ValueError(f"No TRADAS monthly hourly CSV reports found in {raw_dir}")
    months = set()
    days = {}
    for report in reports:
        month, records = read_report(report)
        months.add(month)
        for day, volume in records.items():
            if day in days and days[day] != volume:
                raise ValueError(f"Conflicting records for {day} across reports")
            days[day] = volume

    accepted, excluded = [], []
    last_day = pd.Timestamp(max(months)) + pd.offsets.MonthEnd(0)
    for stamp in pd.date_range(min(months), last_day):
        day = stamp.date()
        if days.get(day) is not None:
            accepted.append((day, days[day]))
        elif day in days:
            excluded.append((day, "incomplete_hourly_row"))
        elif day.replace(day=1) in months:
            excluded.append((day, "no_road_row"))
        else:
            excluded.append((day, "no_monthly_report"))
    if not accepted:
        raise ValueError("No complete 24-hour Road totals found")

    merged_path.parent.mkdir(parents=True, exist_ok=True)
    exclusions_path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(accepted, columns=["Date", "Volume"]).to_csv(merged_path, index=False)
    pd.DataFrame(excluded, columns=["Date", "Reason"]).to_csv(exclusions_path, index=False)
    print(f"{len(reports)} reports | {len(accepted)} daily totals | {len(excluded)} excluded dates")


if __name__ == "__main__":
    combine(ROOT / "data/raw", ROOT / "data/merged_data.csv", ROOT / "results/excluded_dates.csv")
