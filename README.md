# Okanagan Lake Bridge Traffic Volume Prediction

This program predicts daily traffic volume for Highway 97 in Kelowna, BC, known as the Okanagan Lake Bridge. It uses past data and linear regression models for prediction.

## Objective

Okanagan Lake Bridge carries tens of thousands of vehicles per day, so being able to predict future traffic over the bridge will make planning maintenance scheduling and planning for traffic much easier.

This program creates a model that predicts the traffic on the bridge for the future, taking into account features such as trend, day of week, specific month and more. A comparison is made to simple estimate, and against alternative linear models.

## Data

Data is sourced from the TRADAS website, specifically the subpage for Okanagan Lake Bridge.

https://tradas.th.gov.bc.ca/tradas.asp?loc=P-25-1NS

The data can be found in data/raw/, and the data is combined using data_combine.py, merging into data/merged_data.csv

## Method



## Usage

pip install -r requirements.txt

python data_combine.py

python -m streamlit run traffic_volume.py

Outputs written to predictions_for_future.csv

## Key Findings
