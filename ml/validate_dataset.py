
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "ml" / "data" / "incidents.csv"

VALID_SEVERITIES = {1, 2, 3, 4, 5}


def validate_dataset():
    print("Kautilya AI - Dataset Quality Report")
    print("=" * 40)

    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

    df = pd.read_csv(DATA_PATH)

    required_columns = {"description", "severity"}

    if not required_columns.issubset(df.columns):
        raise ValueError("Dataset must contain description and severity columns.")

    print(f"\nTotal records: {len(df)}")

    # Check missing values
    print("\nMissing values:")
    print(df[["description", "severity"]].isnull().sum())

    # Check blank descriptions
    descriptions = df["description"].astype("string").str.strip()
    blank_count = descriptions.eq("").sum()
    print(f"\nBlank descriptions: {blank_count}")

    # Check severity labels
    severity = pd.to_numeric(df["severity"], errors="coerce")
    invalid_labels = severity.isna() | ~severity.isin(VALID_SEVERITIES)

    print(f"Invalid severity labels: {invalid_labels.sum()}")

    # Check duplicate descriptions
    normalized = descriptions.str.lower()
    duplicate_count = normalized.duplicated().sum()
    print(f"Duplicate descriptions: {duplicate_count}")

    # Description length statistics
    lengths = descriptions.str.len()

    print("\nDescription length:")
    print(f"Minimum: {lengths.min()}")
    print(f"Maximum: {lengths.max()}")
    print(f"Average: {lengths.mean():.2f}")

    # Severity distribution
    print("\nSeverity distribution:")
    print(severity.value_counts().sort_index().to_string())

    print("\nValidation completed.")


if __name__ == "__main__":
    validate_dataset()
