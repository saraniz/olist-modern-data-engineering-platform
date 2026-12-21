import pandas as pd
from pathlib import Path


def extract_csv(file_path: Path) -> pd.DataFrame:
    """
    Read a CSV file and return its contents
    as a Pandas DataFrame.
    """
    if not file_path.exists():
        raise FileNotFoundError(
            f"CSV file not found: {file_path}"
        )
    if file_path.suffix.lower() != ".csv":
        raise ValueError(
            "Only CSV files are supported."
        )
    df = pd.read_csv(file_path)
    return df
