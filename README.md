# Okanagan Lake Bridge Traffic Volume Prediction

This program predicts daily traffic volume for Highway 97 in Kelowna, BC, known as the Okanagan Lake Bridge. It uses past data and linear regression models for prediction of future traffic. The results are shown in a streamlit program, with the number of days past the end of the data to predict being possible to modify.

Code by:
Caden Sato

Course: ENGR 418, Applied Machine Learning For Engineers

Team 26: Caden Sato, Hechen Qin, Jingze Sun

## Objective

Okanagan Lake Bridge carries tens of thousands of vehicles per day, so being able to predict future traffic over the bridge will make planning maintenance scheduling and planning for traffic much easier.

This program creates a model that predicts the traffic on the bridge for the future, taking into account features such as trend, day of week, specific month and more. A comparison is made to simple estimate, and against alternative linear models.
The project has a few goals of answers to find, including variation between days for bridge traffic and whether it can be predicted using calendar only, as well as answering whether Ridge and Lasso improve on normal linear regression. Additionally, whether excluding COVID improves the predictions for current data and how accurate the final future prediction of traffic is.

## Data

Data is sourced from the TRADAS website, specifically the subpage for Okanagan Lake Bridge.

https://tradas.th.gov.bc.ca/tradas.asp?loc=P-25-1NS

The data stretches from the first day of 2019 to the end of September 2026.

Disclaimer: There is a gap in the available data from 2019-04-01 to 2019-07-31, plus some individual days in certain places. These gaps likely did not significantly affect data as it is a small percentage of the total, being 186 days total, about 7%. Additionally, the data range covers COVID date ranges.

The data can be found in data, and the data is combined using data_combine.py, merging into lake_bridge_combined.csv. The data is 89 monthly reports with a csv for each month, showing tables of hourly traffic volume. The data used is the Road table and daily total column.

## Method

All of the features, including Trend, Weekend, Current_Day0 to Current_Day6 and Month1 to Month12 all are scaled to between 0 and 1 using MinMaxScaler. The data is then sorted in order of date, with the first 80% being used for training and the last 20% being used for testing. This means the testing always happens on days later than training.

A few models were made, including baseline using all training data, linear regression using all training data, linear regression excluding COVID days, Ridge excluding COVID days and Lasso excluding COVID days.

TimeSeriesSplit was used for Ridge and Lasso, with regularization strength chosen by powers of 10 from 0.0001 to 10000 with 6 folds, which ensured validation happened after training. The final alpha value chosen was 10 for both. I realized after Lasso and Ridge won by a landslide that the COVID data being excluded was making a big difference, so I added linear regression excluding COVID days to make a fair comparison.

The models are evaluated using MSE, RMSE, MAE and R^2. Test RMSE is the main metric used to choose the best model.

## Usage

pip install -r requirements.txt

To regenerate combined data (included in the repository so optional)
python data_combine.py

python -m streamlit run traffic_volume_comparison.py
sometimes this causes issues on windows, can also use this:
py -m streamlit run traffic_volume_comparison.py

Streamlit will open in whatever browser is being used, where you can change the number of days to predict box to be any number from 1 - 180. It cannot be higher than that because the predictions become inaccurate due to straight-line prediction.

Combined data written to lake_bridge_combined.csv
Outputs written to predictions_for_future.csv and Comparison_of_Models.csv
Additionally, Comparison_Between_Test_Predictions.png and Future_Traffic.png are saved, as plots of results.

## Key Findings and Limitations

|Model|MSE|RMSE|MAE|R^2|
|-|-|-|-|-|
|Baseline|62427494.696|7901.11|6650.75|0.1034|
|Linear Regression|19945952.066|4466.089|2940.02|0.7135|
|Ridge|17896071.733|4230.37|3022.11|0.743|
|Lasso|18372495.891|4286.31|3048.58|0.7361|
|Linear Regression (Exclude COVID)|18276809.55|4275.138|3003.93|0.7375|

The dashed lines show a 95% range, using the equation of prediction +- 1.96 x ridge test RMSE.

![Actual Traffic Compared to Ridge Prediction](Comparison_Between_Test_Predictions.png)
![Ridge Predictions](Future_Traffic.png)

The code found that Ridge had the lowest test RMSE and highest R^2 score, so it was used as the prediction method.

Excluding COVID seems to have resulted in the highest improvement, with the test RMSE being lowered by about 4%, with regularization using Ridge only improving by about 1%, with Lasso versus Ridge being a tiny difference. Therefore, either model can be used and almost no difference will be seen in the results. Additionally, if going purely off of test MAE, linear regression with all data actually had the best result. This is likely due to the fact that it did well, but had large errors on single values that were penalized more by RMSE.

In terms of data patterns, weekends had much lower vehicle density than weekdays, which makes sense as school and work likely account for a high amount of traffic. The largest error in the model is on December 25 and January 1st, which are missed by the calendar prediction. This is due to the significance of those days being Christmas Day and New Year's, which is not accounted for in the data. Large sources of error can also be found in other major holidays, which makes this the single biggest improvement that could be made.

This code does not include holidays or weather, which is probably the biggest limitation of the code. Future work could be done to include these. Additionally, steps are taken going through an entire month at a time, causing a jump in the data where regular traffic does not have this. The split of 80-20 is also used for all results, and attempting different train and test splits could result in different outcomes. The baseline also includes COVID data, which causes it to weaker than the baseline without COVID data. Finally, there are missing days in the dataset.
