-- 02_create_warehouse.sql
-- Creates the OLIST_WH virtual warehouse if it does not already exist.
-- X-SMALL size with auto-suspend to control trial credit consumption.

CREATE WAREHOUSE IF NOT EXISTS OLIST_WH
WITH
    WAREHOUSE_SIZE = 'XSMALL'
    AUTO_SUSPEND = 60
    AUTO_RESUME = TRUE
    INITIALLY_SUSPENDED = TRUE;

-- Select the warehouse for the current session.
USE WAREHOUSE OLIST_WH;
