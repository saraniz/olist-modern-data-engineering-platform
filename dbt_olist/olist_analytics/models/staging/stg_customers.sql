-- Staging model: customers
-- Source: workspace.silver.customers
--
-- Purpose: standardise the customers table.
--   - Trim whitespace from city and state.
--   - Uppercase state code for consistent joins/filtering.

SELECT
    customer_id,
    customer_unique_id,
    customer_zip_code_prefix,
    TRIM(customer_city) AS customer_city,
    UPPER(TRIM(customer_state)) AS customer_state
FROM {{ source('silver', 'customers') }}
