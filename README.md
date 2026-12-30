# UC5 – Delivery Delay Control Tower
The Delivery Delay Control Tower is a Streamlit-based application designed to monitor shipment deliveries and identify potential delay-related issues. It provides insights into carrier performance, regional delivery trends, delay severity, and associated costs.

## Project Structure

Delivery Delay Control Tower/
├── data/
│   └── consignments.csv
├── app.py
├── generate_data.py
├── requirements.txt
└── README.md

## Installation and Execution
Install the required libraries:
```bash
py -3.13 -m pip install -r requirements.txt
```
Generate the synthetic shipment dataset:
```bash
py -3.13 generate_data.py
```
Run the application:
```bash
py -3.13 -m streamlit run app.py
```