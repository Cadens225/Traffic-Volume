# Combines all of the csv files into one file into one daily CSV.

import csv;
import glob;
import re;
import pandas as pd;

Months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];

data = glob.glob("data/raw/")
totalRows = [];



df = pd.DataFrame(totalRows, columns = ["Date", "Volume"])

df.to_csv(Output);
