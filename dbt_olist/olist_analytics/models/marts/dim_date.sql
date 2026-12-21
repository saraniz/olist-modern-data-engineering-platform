-- Mart model: dim_date
-- Grain: one row per distinct date.
--
-- Date dimension built from order dates so analysts can group facts by
-- year, quarter, month, day, and day of week without repeating date
-- arithmetic in every query.

WITH all_dates AS (
    -- Collect distinct dates from order timestamps.
    SELECT CAST(order_purchase_timestamp AS DATE) AS order_date
    FROM {{ ref('stg_orders') }}
    WHERE order_purchase_timestamp IS NOT NULL
    UNION
    SELECT CAST(order_delivered_customer_date AS DATE) AS order_date
    FROM {{ ref('stg_orders') }}
    WHERE order_delivered_customer_date IS NOT NULL
)
SELECT
    CAST(FORMAT_DATE('%Y%m%d', order_date) AS INT64) AS date_id,
    order_date AS full_date,
    EXTRACT(YEAR FROM order_date) AS year,
    EXTRACT(QUARTER FROM order_date) AS quarter,
    EXTRACT(MONTH FROM order_date) AS month,
    EXTRACT(DAY FROM order_date) AS day,
    EXTRACT(DAYOFWEEK FROM order_date) AS day_of_week,
    CASE WHEN EXTRACT(DAYOFWEEK FROM order_date) IN (1, 7) THEN TRUE ELSE FALSE END AS is_weekend
FROM all_dates
GROUP BY order_date, date_id, full_date, year, quarter, month, day, day_of_week, is_weekend
ORDER BY full_date
