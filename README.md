# Zippto Night Owl – Data Analytics & GenAI Challenge

## Project Overview
An end-to-end data analytics project analyzing Zippto's late-night grocery delivery business across four Indian cities.

The project evaluates business performance, unit economics, customer retention, delivery performance, refunds, and a free-delivery experiment.

## Technologies Used
- Python
- Pandas and NumPy
- DuckDB and SQL
- Streamlit
- Plotly
- SciPy and Statsmodels

## Project Structure
- `data/raw/` – Original datasets
- `data/processed/` – Cleaned datasets and analysis outputs
- `src/` – Python cleaning and analysis scripts
- `sql/` – SQL queries for business questions
- `dashboard/` – Interactive Streamlit dashboard
- `reports/` – Final analysis report and charts

## Key Findings
- 316,981 cleaned delivered orders.
- Night orders represent 16.89% of launch-period orders.
- Night contribution margin is -₹22.78 per order.
- Night repeat-customer rate is 85.72%.
- Free delivery increased night orders per assigned user by 14.85%.

## How to Run

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the dashboard from the project root:

```bash
streamlit run dashboard/app.py
```

Run SQL analysis:

```bash
python -c "import duckdb; con=duckdb.connect(); con.execute(open('sql/analysis_queries.sql').read()); print('SQL execution successful!')"
```

## Analysis Notes
All timestamps are standardized to IST. Duplicate orders and test records are handled during cleaning. Refunds are analyzed separately and included in net GMV calculations.

Contribution margin includes rider cost, packaging cost, and applicable night-store costs.