#Okanagan Lake Bridge Traffic Volume Prediction

import numpy as np;
import pandas as pd;
import matplotlib.pyplot as plt;

from sklearn.linear_model import LinearRegression;
from sklearn.linear_model import RidgeCV;
from sklearn.linear_model import LassoCV;
from sklearn.model_selection import TimeSeriesSplit;
from sklearn.preprocessing import MinMaxScaler;
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score;

import streamlit as st

raw_data_frame = pd.read_csv("lake_bridge_combined.csv")

st.title("Traffic Prediction for Okanagan Lake Bridge")

number_of_days = st.number_input("Number of days to predict:", 1,90);

data_frame = pd.read_csv("lake_bridge_combined.csv", parse_dates=["Date"]);
data_frame = data_frame.sort_values("Date");

def features(all_dates, date_0):
  total_features = pd.DataFrame()
  total_features["Trend"] = (all_dates-date_0).dt.days / (365 + (1/4));
  total_features["Weekend"] = ((all_dates.dt.dayofweek > 4)).astype(int);
  for n in range(7):
    total_features["Current_Day" + str(n)] = ((all_dates.dt.dayofweek == n)).astype(int)
  for a in range(1,13):
    total_features["Month" + str(a)] = (all_dates.dt.month == a).astype(int)
  return total_features;

date_0 = data_frame["Date"].min()
feature = features(data_frame["Date"], date_0)
  
date = "Date";
Volume = "Volume";

percentTest = 0.2;
daysToPredict = 365.25;
total_split = int(len(data_frame)*(1-percentTest))

X_train = feature.iloc[:total_split]
X_test = feature.iloc[total_split:]
y_train = data_frame["Volume"].iloc[:total_split]
y_test = data_frame["Volume"].iloc[total_split:]

minmax_scaler = MinMaxScaler();
scaled_X_train = minmax_scaler.fit_transform(X_train)
scaled_X_test = minmax_scaler.transform(X_test)

modal = LinearRegression();
modal.fit(scaled_X_train, y_train)
prediction_y_train = modal.predict(scaled_X_train)
prediction_y_test = modal.predict(scaled_X_test)

##

st.write("Overall Model Performance:")

Train_mean_squared_error = mean_squared_error(y_train, prediction_y_train)
Train_root_mean_squared_error = np.sqrt(Train_mean_squared_error)
Train_mean_absolute_error = mean_absolute_error(y_train, prediction_y_train)
Train_R2 = r2_score(y_train, prediction_y_train)

Test_mean_squared_error = mean_squared_error(y_test, prediction_y_test)
Test_root_mean_squared_error = np.sqrt(Test_mean_squared_error)
Test_mean_absolute_error = mean_absolute_error(y_test, prediction_y_test)
Test_R2 = r2_score(y_test, prediction_y_test)

total_results = pd.DataFrame({"Data_Set": ["Train", "Test"], "Mean_Squared_Error": [Train_mean_squared_error, Test_mean_squared_error],
                              "Root_Mean_Squared_Error": [Train_root_mean_squared_error, Test_root_mean_squared_error], "Mean_Absolute_Error": [Train_mean_absolute_error, Test_mean_absolute_error],
                              "R2 Score": [Train_R2, Test_R2]})
st.dataframe(total_results.set_index("Data_Set"))

##

modal.fit(minmax_scaler.transform(feature), data_frame["Volume"])
future_dates_all = pd.Series(pd.date_range(data_frame["Date"].max() + pd.Timedelta(days  = 1), periods = int(number_of_days)))
feature_future = features(future_dates_all, date_0)
future_prediction = modal.predict(minmax_scaler.transform(feature_future))

dataframe_number_of_days = pd.DataFrame({"Date": future_dates_all, "Predicted_Volume": future_prediction})

st.write("Traffic prediction for next " + str(number_of_days) + " days")
st.dataframe(dataframe_number_of_days)

dataframe_number_of_days.to_csv("predictions_for_future.csv")
