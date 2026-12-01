# SQL & Python Business Analytics

A reproducible business analytics pipeline combining **SQLite** (`JOIN`s, CTEs, and Window Functions) with **Python** (`Pandas`, `NumPy`, and `Statsmodels`) to analyze customer segments, revenue growth, and order drivers.

## Repository Structure

- `setup_db.py`: Generates a deterministic SQLite database (`business.db`, `seed=42`) with `customers` (50 records) and `orders` (300 records).
- `queries.sql`: Contains analytical SQL queries demonstrating:
  - Revenue and net sales aggregation across segments and categories (`INNER JOIN`).
  - Month-over-Month (MoM) growth and cumulative revenue (`CTE`, `LAG()`, `SUM() OVER`).
  - Top-spending customers per business segment (`LEFT JOIN`, `RANK() OVER (PARTITION BY ...)`).
- `analyze.py`: Executes SQL extraction into `Pandas`, computes descriptive statistics, and fits an Ordinary Least Squares (`OLS`) regression model via `Statsmodels`.
- `requirements.txt`: Python dependencies (`numpy`, `pandas`, `statsmodels`).

## Setup & Run

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the database setup and statistical analysis:
```bash
python analyze.py
```

