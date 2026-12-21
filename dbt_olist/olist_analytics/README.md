# Olist Analytics dbt project
#
# Transforms Silver Delta tables (workspace.silver.*) into staging,
# intermediate, and mart models for analytics.
#
# Directory layout:
#   models/
#     staging/          - stg_* models: clean + standardise each source
#     intermediate/     - int_* models: combine business logic
#     marts/            - dim_* / fact_* models: star schema for analytics
#
# Commands:
#   dbt debug          - verify connection to Databricks
#   dbt run            - build all models
#   dbt test           - run data tests
#   dbt docs generate  - generate documentation site
#   dbt docs serve     - serve documentation locally
#
# Credentials are supplied via environment variables (see profiles.yml and
# .env.example). Never hardcode tokens or passwords here.
