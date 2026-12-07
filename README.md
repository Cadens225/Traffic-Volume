# Okanagan Lake Bridge Traffic Volume Prediction

## Objective

Linear regression models and past counts on Okanagan Lake Bridge will be used to predict daily traffic volume.

## Data

Data is sourced from the TRADAS website, specifically the subpage for Okanagan Lake Bridge.

https://tradas.th.gov.bc.ca/tradas.asp?loc=P-25-1NS

The data can be found in data/raw/, and the data is combined using data_combine.py, merging into data/merged_data.csv

## Method



## Usage

pip install -r requirements.txt

python data_combine.py

python -m streamlit run traffic_volume.py

Outputs written to results/.

## Key Findings
