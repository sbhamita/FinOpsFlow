from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = BASE_DIR / "dataset" / "processed"

def validate_dataset(file_name):

    file_path = PROCESSED_DIR / file_name

    df = pd.read_csv(file_path)

    print(f"\n========== {file_name} ==========")

    print("Shape:", df.shape)

    print("\nData types:")
    print(df.dtypes)

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nDuplicate records:", df.duplicated().sum())

if __name__ == "__main__":

    validate_dataset("focus_clean.csv")

    validate_dataset("retail_clean.csv")

    print("\nDataset validation completed!")