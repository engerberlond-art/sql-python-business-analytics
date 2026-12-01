-- ============================================================================
-- 1. Revenue & Net Sales by Business Segment and Service Category
-- Demonstrates: INNER JOIN, aggregations, and calculated net revenue metrics
-- ============================================================================
SELECT
    c.segment,
    o.category,
    COUNT(o.order_id) AS total_orders,
    ROUND(SUM(o.amount), 2) AS gross_revenue,
    ROUND(SUM(o.amount * (1.0 - o.discount)), 2) AS net_revenue,
    ROUND(AVG(o.amount * (1.0 - o.discount)), 2) AS avg_net_order_value
FROM orders AS o
INNER JOIN customers AS c
    ON o.customer_id = c.customer_id
GROUP BY
    c.segment,
    o.category
ORDER BY
    net_revenue DESC;


-- ============================================================================
-- 2. Monthly Net Revenue, Month-over-Month (MoM) Growth, and Running Total
-- Demonstrates: CTEs and SQLite Window Functions (LAG, SUM OVER)
-- ============================================================================
WITH monthly_sales AS (
    SELECT
        strftime('%Y-%m', order_date) AS order_month,
        ROUND(SUM(amount * (1.0 - discount)), 2) AS net_revenue
    FROM orders
    GROUP BY
        strftime('%Y-%m', order_date)
),
monthly_metrics AS (
    SELECT
        order_month,
        net_revenue,
        LAG(net_revenue) OVER (ORDER BY order_month) AS prev_month_revenue,
        SUM(net_revenue) OVER (ORDER BY order_month) AS cumulative_revenue
    FROM monthly_sales
)
SELECT
    order_month,
    net_revenue,
    prev_month_revenue,
    ROUND(
        CASE
            WHEN prev_month_revenue IS NULL OR prev_month_revenue = 0 THEN NULL
            ELSE ((net_revenue - prev_month_revenue) / prev_month_revenue) * 100.0
        END,
        2
    ) AS mom_growth_pct,
    ROUND(cumulative_revenue, 2) AS cumulative_revenue
FROM monthly_metrics
ORDER BY
    order_month;


-- ============================================================================
-- 3. Top Customers per Segment by Net Spend
-- Demonstrates: CTEs, LEFT JOIN, and RANK() window function partitioned by segment
-- ============================================================================
WITH customer_spend AS (
    SELECT
        c.customer_id,
        c.name,
        c.segment,
        c.country,
        COUNT(o.order_id) AS order_count,
        ROUND(COALESCE(SUM(o.amount * (1.0 - o.discount)), 0.0), 2) AS total_net_spend
    FROM customers AS c
    LEFT JOIN orders AS o
        ON c.customer_id = o.customer_id
    GROUP BY
        c.customer_id,
        c.name,
        c.segment,
        c.country
),
ranked_customers AS (
    SELECT
        *,
        RANK() OVER (
            PARTITION BY segment
            ORDER BY total_net_spend DESC
        ) AS segment_rank
    FROM customer_spend
)
SELECT
    segment,
    segment_rank,
    customer_id,
    name,
    country,
    order_count,
    total_net_spend
FROM ranked_customers
WHERE segment_rank <= 5
ORDER BY
    segment,
    segment_rank,
    total_net_spend DESC;
