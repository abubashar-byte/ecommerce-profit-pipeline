-- 1. Monthly Revenue, Refunds, Ads Spend & Net Profit
WITH monthly_sales AS (
    SELECT 
        strftime('%Y-%m', order_date) AS month,
        ROUND(SUM(gross_revenue), 2) AS gross_revenue,
        ROUND(SUM(refund_amount), 2) AS total_refunds,
        ROUND(SUM(total_cogs), 2) AS total_cogs
    FROM fact_sales
    GROUP BY 1
),
monthly_ads AS (
    SELECT 
        strftime('%Y-%m', date) AS month,
        ROUND(SUM(spend_amount), 2) AS total_ads_spend
    FROM ads_spend
    GROUP BY 1
)
SELECT 
    s.month,
    s.gross_revenue,
    s.total_refunds,
    COALESCE(a.total_ads_spend, 0) AS ads_spend,
    ROUND((s.gross_revenue - s.total_refunds - s.total_cogs - COALESCE(a.total_ads_spend, 0)), 2) AS net_profit
FROM monthly_sales s
LEFT JOIN monthly_ads a ON s.month = a.month
ORDER BY s.month;

-- 2. Product Profit, Refund Rate & Stock Alerts
SELECT 
    p.product_id,
    p.product_name,
    p.category,
    COALESCE(SUM(f.quantity), 0) AS units_sold,
    ROUND(COALESCE(SUM(f.gross_revenue), 0), 2) AS revenue,
    ROUND(COALESCE(SUM(f.refund_amount), 0), 2) AS refunds,
    ROUND(COALESCE(SUM(f.gross_profit), 0), 2) AS product_profit,
    ROUND((COALESCE(SUM(f.refund_amount), 0) * 100.0 / NULLIF(COALESCE(SUM(f.gross_revenue), 0), 0)), 2) AS refund_rate_pct,
    p.current_stock,
    p.reorder_level,
    CASE 
        WHEN p.current_stock <= p.reorder_level THEN 'RESTOCK NOW'
        ELSE 'OK'
    END AS stock_status
FROM products p
LEFT JOIN fact_sales f ON p.product_id = f.product_id
GROUP BY p.product_id
ORDER BY product_profit DESC;

-- 3. Repeat Customers (Customer Retention)
SELECT 
    customer_id,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(net_revenue), 2) AS lifetime_value
FROM fact_sales
GROUP BY customer_id
HAVING total_orders > 1
ORDER BY lifetime_value DESC;
