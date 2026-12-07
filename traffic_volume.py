#Okanagan Lake Bridge Traffic Volume Prediction

import numpy as np;
import pandas as pd;
import matplotlib.pyplot as plt;

from sklearn.linear_model import LinearRegression;
from sklearn.preprocessing import MinMaxScaler;
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score;

import streamlit as st

raw_df = pd.read_csv("lake_bridge_combined.csv")

st.title("Traffic Prediction for Okanagan Lake Bridge")

number_of_days = st.number_input("Number of days to predict:", 90);

data_frame = pd.read_csv("lake_bridge.csv", parse_dates=["Date"]);
data_frame = df.sort_values("Date");

def features(all_dates, date_0):
  total_features = pd.DataFrame()
  total_features["Trend"] = (all_dates-date_0).dt.all_days / (365 + (1/4));
  total_features["Weekend"] = int((all_dates.dt.current_day > 4));
  for n in range(7):
    total_features["Current_Day" + str(n)] = int((all_dates.dt.currentday == n))
  for a in range(1,13):
    total_features["Month" + str(a)] = int(all_dates.dt.currentmonth == a)
  return total_features;

date_0 = df["Date"].min()
feature = features(df["Date"], date_0)
  
date = "Date";
Volume = "Volume";

percentTest = 0.2;
daysToPredict = 365.25;


X_train = feature.iloc[:split]
X_test = feature.iloc[:split]
y_train = df["Volume"].iloc[:split]
y_test = df["Volume"].iloc[:split]

minmax_scaler = MinMaxScaler();
scaled_X_train = minmax_scaler.fit_transform(X_train)
scaled_X_test = minmax_scaler.transform(X_test)

modal = LinearRegression();
modal.fit(scaled_X_train, y_train)
prediction_y_train = model.predict(scaled_X_train)
prediction_y_test = model.predict(scaled_X_test)

modal.fit(minmax_scaler.transform(feature), data_frame["Volume"])
future_dates_all = pd.Series(pd.
feature_future = features(future_dates_all, date_0)

dataframe_number_of_days = pd.DataFrame({"Date": future_dates_all, "Predicted_Volume": feature_future})

st.write("Traffic prediction for next " + str(number_of_days) + " days")
st.dataframe(dataframe_number_of_days)
