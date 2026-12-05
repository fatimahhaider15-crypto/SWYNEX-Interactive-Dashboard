# SWYNEX Interactive Dashboard — Cafe Sales Analysis

An interactive Business Intelligence dashboard built with **Python, Streamlit, Pandas, and Plotly** for **SWYNEX Internship — Task 3**.

## Features
- **KPI Metrics:** Total Revenue, Total Orders, Units Sold, Average Order Value (AOV), and Top Revenue Item.
- **Interactive Sidebar Filters:** Date Range, Item, Payment Method, Order Location, and an option to exclude `"Unknown"` categories.
- **Interactive Visualizations:**
  - Monthly Revenue Trend (Line Chart)
  - Revenue by Item (Horizontal Bar Chart)
  - Payment Method Distribution (Donut Chart)
  - Sales by Location (Bar Chart)
  - Revenue by Day of Week (Bar Chart)
- **Data Export:** View filtered records and download them as CSV.

## Key Findings (2023 Cafe Sales Dataset — 9,514 Orders)
- **Total Revenue:** $84,868.50 | **Units Sold:** 28,744 | **Average Order Value:** $8.92
- **Top Revenue Item:** Salad ($18,220.00 — 21.47% of total revenue)
- **Most Popular Item by Volume:** Coffee (3,766 units across 1,241 orders)
- **Peak Sales Month:** June 2023 ($7,353.00)

## How to Run Locally
```bash
git clone https://github.com/<YOUR_USERNAME>/SWYNEX-Interactive-Dashboard.git
cd SWYNEX-Interactive-Dashboard
pip install -r requirements.txt
streamlit run app.py
