import pandas as pd
from pathlib import Path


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
