# Combines all of the csv files into one file into one daily CSV.

import csv;
import glob;
import re;
import pandas as pd;

Months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];

data = glob.glob("data/raw/")
totalRows = [];
for path in data("data/raw/*.csv"):
  




dataframe = pd.DataFrame(totalRows, columns = ["Date", "Volume"])
dataframe = df.sort_values("Date")
dataframe.to_csv("okanagan_lake_bridge.csv")
