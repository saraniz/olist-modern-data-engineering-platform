-- Mart model: dim_customers
-- Grain: one row per customer.
--
-- Customer dimension with clean, standardised attributes for grouping
-- and filtering orders by customer location.

SELECT
    customer_id,
    customer_unique_id,
    customer_zip_code_prefix,
    customer_city,
    customer_state
FROM {{ ref('stg_customers') }}
