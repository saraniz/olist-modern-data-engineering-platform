-- Mart model: fact_orders
-- Grain: one row per order.
--
-- Central order fact table. Foreign keys to dim_customers (customer_id)
-- and dim_date (order_date). Measures: order count (additive via count).

SELECT
    order_id,
    customer_id,
    order_status,
    order_purchase_timestamp,
    order_approved_at,
    order_delivered_carrier_date,
    order_delivered_customer_date,
    order_estimated_delivery_date,
    -- Delivery performance flag: true if delivered after the estimate.
    CASE
        WHEN order_delivered_customer_date IS NOT NULL
             AND order_estimated_delivery_date IS NOT NULL
             AND order_delivered_customer_date > order_estimated_delivery_date
        THEN TRUE
        ELSE FALSE
    END AS is_late_delivery,
    -- Date dimension key for the purchase date.
    CAST(order_purchase_timestamp AS DATE) AS order_date
FROM {{ ref('stg_orders') }}
