#Okanagan Lake Bridge Traffic Volume Prediction

import numpy as np;
import pandas as pd;
import matplotlib.pyplot as plt;

from sklearn.linear_model import LinearRegression;
from sklearn.preprocessing import MinMaxScaler;
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score;

date = "Date";
Volume = "Volume";

percentTest = 0.2;
daysToPredict = 365;

raw_df = pd.read_csv("merged_data.csv")
