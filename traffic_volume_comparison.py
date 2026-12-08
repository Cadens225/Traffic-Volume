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

number_of_days = st.number_input("Number of days to predict:", 1,180,180);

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

covid_exclude = (data_frame["Date"].between("2020-03-12", "2021-06-30").values)
date_of_split = data_frame["Date"].iloc[total_split]
rows_for_test = (data_frame["Date"] >= date_of_split).values
train_rows_all = ~rows_for_test
overall_train_rows = ~rows_for_test & ~covid_exclude

##
              
##

st.write("Overall Model Performance:")

overall_weekday = data_frame["Date"].dt.dayofweek
mean_for_weekday = y_train.groupby(overall_weekday).mean()
              
Train_mean_squared_error = mean_squared_error(y_train, prediction_y_train)
Train_root_mean_squared_error = np.sqrt(Train_mean_squared_error)
Train_mean_absolute_error = mean_absolute_error(y_train, prediction_y_train)
Train_R2 = r2_score(y_train, prediction_y_train)

Test_mean_squared_error = mean_squared_error(y_test, prediction_y_test)
Test_root_mean_squared_error = np.sqrt(Test_mean_squared_error)
Test_mean_absolute_error = mean_absolute_error(y_test, prediction_y_test)
Test_R2 = r2_score(y_test, prediction_y_test)

##

base_train_prediction = overall_weekday.iloc[:total_split].map(mean_for_weekday)
base_test_prediction = overall_weekday.iloc[total_split:].map(mean_for_weekday)

base_Train_mean_squared_error = mean_squared_error(y_train, base_train_prediction)
base_Train_root_mean_squared_error = np.sqrt(base_Train_mean_squared_error)
base_Train_mean_absolute_error = mean_absolute_error(y_train, base_train_prediction)
base_Train_R2 = r2_score(y_train, base_train_prediction)

base_Test_mean_squared_error = mean_squared_error(y_test, base_test_prediction)
base_Test_root_mean_squared_error = np.sqrt(base_Test_mean_squared_error)
base_Test_mean_absolute_error = mean_absolute_error(y_test, base_test_prediction)
base_Test_R2 = r2_score(y_test, base_test_prediction)
       
##

new_scalar = MinMaxScaler()
new_X_train = new_scalar.fit_transform(feature[overall_train_rows]);
new_X_test = new_scalar.transform(feature[rows_for_test]);
new_y_train = data_frame["Volume"][overall_train_rows];

# 6 is a nice middleground
time_series_split = TimeSeriesSplit(n_splits = 6) 

ridge_CV_model = RidgeCV(alphas = [0.0001, 0.001, 0.01, 0.1, 1, 10, 100, 1000, 10000], cv=time_series_split)
lasso_CV_model = LassoCV(alphas = [0.0001, 0.001, 0.01, 0.1, 1, 10, 100, 1000, 10000], cv=time_series_split)
no_covid_linear = LinearRegression()

ridge_CV_model.fit(new_X_train, new_y_train)
ridge_train_prediction = ridge_CV_model.predict(new_X_train)
ridge_test_prediction = ridge_CV_model.predict(new_X_test)

lasso_CV_model.fit(new_X_train, new_y_train)
lasso_train_prediction = lasso_CV_model.predict(new_X_train)
lasso_test_prediction = lasso_CV_model.predict(new_X_test)

no_covid_linear.fit(new_X_train, new_y_train)
train_prediction_no_covid_linear = no_covid_linear.predict(new_X_train)
test_prediction_no_covid_linear = no_covid_linear.predict(new_X_test)

##

ridge_CV_model_train_mean_squared_error = mean_squared_error(new_y_train, ridge_train_prediction)
ridge_CV_model_train_root_mean_squared_error = np.sqrt(ridge_CV_model_train_mean_squared_error)
ridge_CV_model_train_mean_absolute_error = mean_absolute_error(new_y_train, ridge_train_prediction)
ridge_CV_model_train_R2 = r2_score(new_y_train, ridge_train_prediction)

ridge_CV_model_test_mean_squared_error = mean_squared_error(y_test, ridge_test_prediction)
ridge_CV_model_test_root_mean_squared_error = np.sqrt(ridge_CV_model_test_mean_squared_error)
ridge_CV_model_test_mean_absolute_error = mean_absolute_error(y_test, ridge_test_prediction)
ridge_CV_model_test_R2 = r2_score(y_test, ridge_test_prediction)

lasso_CV_model_train_mean_squared_error = mean_squared_error(new_y_train, lasso_train_prediction)
lasso_CV_model_train_root_mean_squared_error = np.sqrt(lasso_CV_model_train_mean_squared_error)
lasso_CV_model_train_mean_absolute_error = mean_absolute_error(new_y_train, lasso_train_prediction)
lasso_CV_model_train_R2 = r2_score(new_y_train, lasso_train_prediction)

lasso_CV_model_test_mean_squared_error = mean_squared_error(y_test, lasso_test_prediction)
lasso_CV_model_test_root_mean_squared_error = np.sqrt(lasso_CV_model_test_mean_squared_error)
lasso_CV_model_test_mean_absolute_error = mean_absolute_error(y_test, lasso_test_prediction)
lasso_CV_model_test_R2 = r2_score(y_test, lasso_test_prediction)

no_covid_linear_train_mean_squared_error = mean_squared_error(new_y_train, train_prediction_no_covid_linear)
no_covid_linear_train_root_mean_squared_error = np.sqrt(no_covid_linear_train_mean_squared_error)
no_covid_linear_train_mean_absolute_error = mean_absolute_error(new_y_train, train_prediction_no_covid_linear)
no_covid_linear_train_R2 = r2_score(new_y_train, train_prediction_no_covid_linear)

no_covid_linear_test_mean_squared_error = mean_squared_error(y_test, test_prediction_no_covid_linear)
no_covid_linear_test_root_mean_squared_error = np.sqrt(no_covid_linear_test_mean_squared_error)
no_covid_linear_test_mean_absolute_error = mean_absolute_error(y_test, test_prediction_no_covid_linear)
no_covid_linear_test_R2 = r2_score(y_test, test_prediction_no_covid_linear)

##
            
linear_total_results = pd.DataFrame({"Data_Set": ["Train", "Test"], "Mean Squared Error": [Train_mean_squared_error, Test_mean_squared_error],
                              "Root Mean Squared Error": [Train_root_mean_squared_error, Test_root_mean_squared_error], "Mean Absolute Error": [Train_mean_absolute_error, Test_mean_absolute_error],
                              "R2 Score": [Train_R2, Test_R2]})

base_total_results = pd.DataFrame({"Data_Set": ["Train", "Test"], "Mean Squared Error": [base_Train_mean_squared_error, base_Test_mean_squared_error],
                              "Root Mean Squared Error": [base_Train_root_mean_squared_error, base_Test_root_mean_squared_error], "Mean Absolute Error": [base_Train_mean_absolute_error, base_Test_mean_absolute_error],
                              "R2 Score": [base_Train_R2, base_Test_R2]})

ridge_total_results = pd.DataFrame({"Data_Set": ["Train", "Test"], "Mean Squared Error": [ridge_CV_model_train_mean_squared_error, ridge_CV_model_test_mean_squared_error],
                              "Root Mean Squared Error": [ridge_CV_model_train_root_mean_squared_error, ridge_CV_model_test_root_mean_squared_error], "Mean Absolute Error": [ridge_CV_model_train_mean_absolute_error, ridge_CV_model_test_mean_absolute_error],
                              "R2 Score": [ridge_CV_model_train_R2, ridge_CV_model_test_R2]})

lasso_total_results = pd.DataFrame({"Data_Set": ["Train", "Test"], "Mean Squared Error": [lasso_CV_model_train_mean_squared_error, lasso_CV_model_test_mean_squared_error],
                              "Root Mean Squared Error": [lasso_CV_model_train_root_mean_squared_error, lasso_CV_model_test_root_mean_squared_error], "Mean Absolute Error": [lasso_CV_model_train_mean_absolute_error, lasso_CV_model_test_mean_absolute_error],
                              "R2 Score": [lasso_CV_model_train_R2, lasso_CV_model_test_R2]})

no_covid_linear_total_results = pd.DataFrame({"Data_Set": ["Train", "Test"], "Mean Squared Error": [no_covid_linear_train_mean_squared_error, no_covid_linear_test_mean_squared_error],
                              "Root Mean Squared Error": [no_covid_linear_train_root_mean_squared_error, no_covid_linear_test_root_mean_squared_error], "Mean Absolute Error": [no_covid_linear_train_mean_absolute_error, no_covid_linear_test_mean_absolute_error],
                              "R2 Score": [no_covid_linear_train_R2, no_covid_linear_test_R2]})

st.write("Baseline Model:")
st.dataframe(base_total_results.set_index("Data_Set"))
st.write("Linear Regression Model (All Data):")
st.dataframe(linear_total_results.set_index("Data_Set"))
st.write("Ridge Model:")
st.dataframe(ridge_total_results.set_index("Data_Set"))
st.write("Lasso Model:")
st.dataframe(lasso_total_results.set_index("Data_Set"))
st.write("Linear Regression Model (No COVID):")
st.dataframe(no_covid_linear_total_results.set_index("Data_Set"))

total_results = pd.concat({"Base": base_total_results.set_index("Data_Set"), "LinearRegression": linear_total_results.set_index("Data_Set"), "LinearRegression_No_Covid": no_covid_linear_total_results.set_index("Data_Set"), "Ridge": ridge_total_results.set_index("Data_Set"), "Lasso": lasso_total_results.set_index("Data_Set")}, names=["Model"])
total_results.to_csv("Comparison_of_Models.csv")

##

st.write("Ridge Alpha (Evaluation Model) = " + str(ridge_CV_model.alpha_))

st.subheader("Lowest overall Test RMSE (Ridge):")
figure, plot_area = plt.subplots()
plot_area.plot(data_frame["Date"].iloc[total_split:], y_test, label="Actual Traffic")
plot_area.plot(data_frame["Date"].iloc[total_split:], ridge_test_prediction, label="Ridge Predicted Traffic")
plot_area.set_xlabel("Dates")
figure.autofmt_xdate()
plot_area.set_ylabel("Total Vehicles Each Day")
plot_area.legend();
st.pyplot(figure);
figure.savefig("Comparison_Between_Test_Predictions.png")

##

scalar_final = MinMaxScaler()
ridge_results = RidgeCV(alphas = [0.0001, 0.001, 0.01, 0.1, 1, 10, 100, 1000, 10000], cv=time_series_split)
ridge_results.fit(scalar_final.fit_transform(feature[~covid_exclude]), data_frame["Volume"][~covid_exclude])

future_dates_all = pd.Series(pd.date_range(data_frame["Date"].max() + pd.Timedelta(days  = 1), periods = int(number_of_days)))
feature_future = features(future_dates_all, date_0)
future_prediction = ridge_results.predict(scalar_final.transform(feature_future))

dataframe_number_of_days = pd.DataFrame({"Date": future_dates_all, "Predicted_Volume": future_prediction})

# 95% range
z = 1.96

dataframe_number_of_days["Lower_Bound"] = future_prediction - z*ridge_CV_model_test_root_mean_squared_error
dataframe_number_of_days["Upper_Bound"] = future_prediction + z*ridge_CV_model_test_root_mean_squared_error

st.subheader("Future Traffic")
figure2, future_area = plt.subplots()
future_area.plot(dataframe_number_of_days["Date"], dataframe_number_of_days["Predicted_Volume"], label="Ridge Future Traffic")
future_area.plot(dataframe_number_of_days["Date"], dataframe_number_of_days["Lower_Bound"], linestyle="--", label="Lower Overall Bound (95%)")
future_area.plot(dataframe_number_of_days["Date"], dataframe_number_of_days["Upper_Bound"], linestyle="--", label="Upper Overall Bound (95%)")
future_area.set_xlabel("Dates")
figure2.autofmt_xdate()
future_area.set_ylabel("Predicted Vehicles Each Day")
future_area.legend()
st.pyplot(figure2);
figure2.savefig("Future_Traffic.png")

st.subheader("Traffic prediction for next " + str(number_of_days) + " days for Ridge")
st.dataframe(dataframe_number_of_days);

dataframe_number_of_days.to_csv("predictions_for_future.csv")

all_coefficients = pd.DataFrame({"Feature": feature.columns, "Ridge": ridge_CV_model.coef_, "Lasso": lasso_CV_model.coef_}).set_index("Feature")
st.subheader("All Model Coefficients:")
st.dataframe(all_coefficients)
