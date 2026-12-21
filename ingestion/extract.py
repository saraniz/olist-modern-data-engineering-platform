import pandas as pd
from pathlib import Path

from ingestion.config import DATASETS, INGESTED_DATA_DIR, RAW_DATA_DIR
from ingestion.metadata import generate_metadata
from ingestion.schemas import validate_schema
from ingestion.utils import save_as_parquet


def extract_csv(file_path: Path) -> pd.DataFrame:
    """
    Read a CSV file and return its contents
    as a Pandas DataFrame.

    Parameters
    ----------
    file_path : Path
        Absolute or relative path to the CSV file to read.

    Returns
    -------
    pd.DataFrame
        The contents of the CSV file as a DataFrame.

    Raises
    ------
    FileNotFoundError
        If the file does not exist at the given path.
    ValueError
        If the file is not a CSV file.
    """
    # Coerce to Path so callers may pass a string or a Path object.
    file_path = Path(file_path)

    # Fail fast if the source file does not exist.
    if not file_path.exists():
        raise FileNotFoundError(
            f"CSV file not found: {file_path}"
        )

    # Only CSV files are supported by this extractor.
    if file_path.suffix.lower() != ".csv":
        raise ValueError(
            "Only CSV files are supported."
        )

    # Read the CSV into a Pandas DataFrame and return it.
    df = pd.read_csv(file_path)
    return df


def extract_all_datasets() -> tuple:
    """
    Extract all configured CSV datasets.

    Iterates over the DATASETS mapping defined in config.py,
    reads each CSV file using extract_csv(), captures ingestion
    metadata for each dataset, and stores the resulting
    DataFrames in a dictionary keyed by dataset name.

    Returns
    -------
    tuple
        A tuple of (extracted_data, metadata_records) where:
        - extracted_data : dict mapping dataset names to DataFrames
        - metadata_records : list of metadata dicts, one per dataset
    """
    extracted_data = {}
    metadata_records = []
    for dataset_name, filename in DATASETS.items():
        file_path = RAW_DATA_DIR / filename
        df = extract_csv(file_path)
        extracted_data[dataset_name] = df

        metadata = generate_metadata(
            dataset_name,
            filename,
            df,
        )
        metadata_records.append(metadata)

        # Fail-fast: stop the pipeline if the schema is invalid.
        validation = validate_schema(
            dataset_name,
            df.columns.tolist(),
        )
        if not validation["valid"]:
            raise ValueError(
                f"Schema validation failed for "
                f"{dataset_name}: "
                f"{validation['missing_columns']}"
            )

        # Persist the validated dataset as Parquet.
        output_path = INGESTED_DATA_DIR / f"{dataset_name}.parquet"
        save_as_parquet(df, output_path)

        print(
            f"Successfully extracted {dataset_name}: "
            f"{len(df)} records"
        )
    return extracted_data, metadata_records
