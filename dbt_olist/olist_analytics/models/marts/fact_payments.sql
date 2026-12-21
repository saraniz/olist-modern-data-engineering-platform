-- Mart model: fact_payments
-- Grain: one row per payment (order_id + payment_sequential).
--
-- Payment-level fact. One order can have multiple payments, so this is
-- more granular than fact_orders. Measures: payment_value (additive).

SELECT
    order_id,
    payment_sequential,
    payment_type,
    payment_installments,
    payment_value,
    customer_id,
    order_purchase_timestamp,
    order_status
FROM {{ source('silver', 'order_payments') }}
LEFT JOIN {{ ref('stg_orders') }} o
    USING (order_id)
