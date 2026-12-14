# Okanagan Lake Bridge Traffic Volume Prediction

This program predicts daily traffic volume for Highway 97 in Kelowna, BC, known as the Okanagan Lake Bridge. It uses past data and linear regression models for prediction of future traffic. The results are shown in a streamlit program, with the number of days past the end of the data to predict being possible to modify.

Code by:
Caden Sato
Course: ENGR 418, Applied Machine Learning For Engineers
Team 26
Caden Sato
Hechen Qin
Jingze Sun

## Objective

Okanagan Lake Bridge carries tens of thousands of vehicles per day, so being able to predict future traffic over the bridge will make planning maintenance scheduling and planning for traffic much easier.

This program creates a model that predicts the traffic on the bridge for the future, taking into account features such as trend, day of week, specific month and more. A comparison is made to simple estimate, and against alternative linear models.
The project has a few goals of answers to find, including variation between days for bridge traffic and whether it can be predicted using calendar only, as well as answering whether Ridge and Lasso improve on normal linear regression. Additionally, whether excluding COVID improves the predictions for current data and how accurate the final future prediction of traffic is.

## Data

Data is sourced from the TRADAS website, specifically the subpage for Okanagan Lake Bridge.

https://tradas.th.gov.bc.ca/tradas.asp?loc=P-25-1NS

The data stretches from the first day of 2019 to the end of September 2026.

Disclaimer: There is a gap in the available data from 2019-04-01 to 2019-07-31, plus some individual days in certain places. These gaps likely did not significantly affect data as it is a small percentage of the total. Additionally, the data range covers COVID date ranges.

The data can be found in data, and the data is combined using data_combine.py, merging into lake_bridge_combined.csv. The data is 89 monthly reports with a csv for each month, showing tables of hourly traffic volume. The data used is the Road table and daily total column.

## Method

The best model was chosen using the highest Test RMSE.

## Usage

pip install -r requirements.txt

To regenerate combined data (included in the repository so optional)
python data_combine.py

python -m streamlit run traffic_volume_comparison.py

Streamlit will open in whatever browser is being used, where you can change the number of days to predict box to be any number from 1 - 180. It cannot be higher than that because the predictions become inaccurate due to straight-line prediction.

Combined data written to lake_bridge_combined.csv
Outputs written to predictions_for_future.csv and Comparison_of_Models.csv

## Key Findings and Limitations

The variation 

This code does not include holidays or weather, which is probably the biggest limitation of the code. Future work could be done to include these. Additionally, steps are taken going through an entire month at a time, causing a jump in the data where regular traffic does not have this. The split of 80-20 is also used for all results, and attempting different train and test splits could result in different outcomes. The baseline also includes COVID data, which causes it to weaker than the baseline without COVID data. Finally, there are missing days in the dataset.
