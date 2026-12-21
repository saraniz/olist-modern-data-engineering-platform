-- 03_create_schemas.sql
-- Creates the RAW and ANALYTICS schemas inside OLIST_DW.
-- RAW: stores Silver dataset copies transferred from Databricks.
-- ANALYTICS: reserved for dbt staging, intermediate, and mart models.

USE DATABASE OLIST_DW;

CREATE SCHEMA IF NOT EXISTS RAW;
CREATE SCHEMA IF NOT EXISTS ANALYTICS;

-- List schemas to confirm creation.
SHOW SCHEMAS IN DATABASE OLIST_DW;
