# Combines all of the csv files into one file into one daily CSV.

import csv;
import glob;
import re;
import pandas as pd;

from datetime import datetime

Months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
data = glob.glob("data/raw/*.csv")
lake_bridge = False;

totalRows = [];
for path in data:
  with open(path, newline="") as o:
    for row in csv.reader(o):
      all_cells=[];
      for a in row:
        if a.strip() != "":
          all_cells.append(a)
      if "Monthly Hourly Volume" in " ".join(all_cells):
        lake_bridge = "Road" in all_cells
        for a in all_cells:
          try:
            date_time = datetime.strptime(a, "%B %Y")
            datetime_month = date_time.month;
            datetime_year = date_time.year;
          except ValueError:
            pass
      elif lake_bridge and len(all_cells) >= 26 and all_cells[0].isdigit():
        all_text = all_cells[-1];
        full_total = int(all_text.replace(",", ""));
        totalRows.append((datetime(datetime_year, datetime_month, int(all_cells[0])), full_total));

dataframe = pd.DataFrame(totalRows, columns = ["Date", "Volume"])
dataframe.to_csv("lake_bridge_combined.csv", index=False)
