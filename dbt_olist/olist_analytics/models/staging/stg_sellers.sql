-- Staging model: sellers
-- Source: workspace.silver.sellers
--
-- Purpose: standardise the sellers table.
--   - Trim whitespace from city and state.
--   - Uppercase state code for consistent joins/filtering.

SELECT
    seller_id,
    seller_zip_code_prefix,
    TRIM(seller_city) AS seller_city,
    UPPER(TRIM(seller_state)) AS seller_state
FROM {{ source('silver', 'sellers') }}
