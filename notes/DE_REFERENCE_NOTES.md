# Data Engineering Reference Notes

## Purpose

These notes summarize what was built in each phase of the Olist Modern Data Engineering Platform, explained from a Data Engineering perspective for future reference.

---

# Module 01 — Project Setup and Data Exploration

## What we did

- Initialized a Git repository and created the project structure.
- Downloaded and organized the Brazilian E-Commerce Public Dataset by Olist (9 CSV files) into `data/raw/`.
- Set up an isolated Python virtual environment (`.venv`) and installed dependencies (`pandas`, `numpy`, `matplotlib`, `seaborn`, `jupyter`, `ipykernel`, `python-dotenv`), recorded in `requirements.txt`.
- Built an exploration notebook (`notebooks/01_dataset_exploration.ipynb`) to profile all 9 datasets.
- Documented dataset relationships, data dictionary, project scope, and technical decisions in `docs/`.

## Data Engineering concepts

### Data profiling
Before building any pipeline, we profile the source data to understand:
- Row and column counts.
- Column names and data types.
- Missing values and their distribution.
- Duplicate records.
- Whether timestamps are stored as strings.

This prevents building transformations on assumptions.

### Data lineage & reproducibility
Raw CSVs are preserved unchanged in `data/raw/` and ignored by Git (`data/raw/` in `.gitignore`). This keeps the original source intact so transformations can be reproduced if something goes wrong.

### Separation of raw vs sample data
- `data/raw/`: original source data, never modified.
- `data/sample/`: smaller subsets for local development/testing (kept empty for now).

---

# Module 02 — Python Data Ingestion

## What is data ingestion?

Data ingestion is the process of collecting data from a source system and bringing it into a system where it can be stored, processed, and analyzed.

In this project:
- **Source:** Olist CSV files in `data/raw/`.
- **Ingestion technology:** Python + Pandas.
- **Destination:** Organized storage (`data/ingested/` as Parquet).
- **Output:** Ingested datasets plus ingestion metadata and a validation report.

## What we built (ingestion package)

| File | Responsibility |
|------|----------------|
| `ingestion/__init__.py` | Marks `ingestion` as a Python package. |
| `ingestion/config.py` | Centralized paths: project root, raw data dir, ingested data dir, reports dir. Uses `__file__` so paths resolve regardless of working directory. |
| `ingestion/extract.py` | `extract_csv(file_path)` — reads one CSV with existence + extension validation, returns a DataFrame. |

## What is Parquet?

Parquet is a columnar, binary file format (unlike CSV which is row-oriented text).

### Why Parquet over CSV for ingested storage?

| Benefit | Explanation |
|---------|-------------|
| Columnar storage | Reads only the columns needed for a query, reducing I/O. |
| Data type preservation | Types are stored with the schema; CSV loses type info on write/read. |
| Compression | Smaller files on disk than equivalent CSVs. |
| Splittable | Can be read in parallel by distributed engines (Spark, Databricks). |
| Lakehouse integration | Native format for Delta Lake / Databricks Bronze layer. |

## Pipeline flow (Module 02)

1. Read CSV from `data/raw/` via `extract_csv`.
2. (Future steps) Validate schema against expected columns.
3. Save as Parquet to `data/ingested/<dataset>.parquet`.
4. Capture ingestion metadata (dataset name, source file, UTC timestamp, row/column count, status).
5. Write an ingestion report to `reports/ingestion_report.csv`.
6. Original CSVs in `data/raw/` remain untouched.

## Why separate metadata from data?

We do not append ingestion timestamps to every row of the source data. Instead, we keep a separate ingestion manifest/report. This keeps source data clean while preserving when/how each dataset was ingested — supporting data lineage.

## Why UTC timestamps?

Different systems run in different time zones. `datetime.now(timezone.utc)` provides a single, consistent reference for all ingestion events, which matters when integrating multiple services or scheduling jobs across regions.

## File storage convention

```
data/
├── raw/          # Original CSVs (unchanged, git-ignored)
├── ingested/     # Processed Parquet outputs (git-ignored)
└── sample/       # Small subsets for local testing (empty for now)
```

Both `data/raw/` and `data/ingested/` are excluded from Git because they are large generated/source artifacts, not code.

---

# Module 01 remaining steps (context)

- **Step 05:** Documented primary/foreign keys, cardinality (mostly one-to-many), referential integrity (all orders/items/payments/reviews reference valid parents), and join duplication risks (avoid joining Order Items + Payments directly on `order_id`).
- **Step 07:** Wrote `PROJECT_SCOPE.md`, `DATASET_DOCUMENTATION.md`, `DATA_DICTIONARY.md`, `TECHNICAL_DECISIONS.md`, and updated `README.md`.

---

# Data Engineering glossary (for reference)

| Term | Meaning |
|------|---------|
| Ingestion | Collecting data from a source into a storage/processing system. |
| DataFrame | Pandas two-dimensional labeled data structure (rows + columns). |
| Parquet | Columnar binary file format optimized for analytical queries. |
| Data lineage | Tracking where data came from and how it moved/transformed. |
| Schema validation | Checking that a dataset contains expected columns before processing. |
| Fail-fast | Stopping the pipeline immediately when a critical error occurs (e.g., missing file). |
| UTC | Coordinated Universal Time — consistent time reference across systems. |
| Bronze layer | Raw, minimally processed data landing zone (Module 03 target). |
