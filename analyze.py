import sqlite3
import numpy as np
import pandas as pd
import statsmodels.api as sm
from setup_db import create_database


def run_analytics(db_path: str = "business.db", seed: int = 42) -> None:
    np.random.seed(seed)
    create_database(db_path=db_path, seed=seed)

    conn = sqlite3.connect(db_path)
    query = """
        SELECT
            o.order_id,
            o.customer_id,
            o.order_date,
            o.category,
            o.amount,
            o.discount,
            (o.amount * (1.0 - o.discount)) AS net_amount,
            c.segment,
            c.country,
            c.signup_date
        FROM orders AS o
        INNER JOIN customers AS c
            ON o.customer_id = c.customer_id;
    """
    df = pd.read_sql_query(query, conn)
    conn.close()

    df["order_date"] = pd.to_datetime(df["order_date"])
    df["signup_date"] = pd.to_datetime(df["signup_date"])
    df["days_since_signup"] = (df["order_date"] - df["signup_date"]).dt.days

    # 1. Summary statistics by service category
    category_summary = (
        df.groupby("category", as_index=False)
        .agg(
            orders_count=("order_id", "count"),
            mean_net_amount=("net_amount", "mean"),
            median_net_amount=("net_amount", "median"),
            std_net_amount=("net_amount", "std"),
            total_net_revenue=("net_amount", "sum"),
        )
        .sort_values(by="total_net_revenue", ascending=False)
    )

    print("=== Summary by Service Category ===")
    print(category_summary.round(2).to_string(index=False))

    # 2. OLS Regression: predicting net_amount from discount, segment, and days_since_signup
    design_matrix = pd.get_dummies(
        df[["discount", "days_since_signup", "segment"]],
        columns=["segment"],
        drop_first=True,
        dtype=float,
    )
    X = sm.add_constant(design_matrix)
    y = df["net_amount"].astype(float)

    model = sm.OLS(y, X).fit()
    print("\n=== OLS Regression Summary ===")
    print(model.summary().tables[1])
    print(f"R-squared: {model.rsquared:.4f} | Adj. R-squared: {model.rsquared_adj:.4f}")


if __name__ == "__main__":
    run_analytics()
