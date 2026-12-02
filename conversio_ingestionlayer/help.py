
from pathlib import Path
import pandas as pd


def read_file(path):
    ext = path.suffix.lower()

    if ext == ".csv":
        data = pd.read_csv(path)

    elif ext == ".json":
        data = pd.read_json(path)

    elif ext == ".jsonl":
        data = pd.read_json(path, lines=True)

    elif ext in [".xlsx", ".xls"]:
        data = pd.read_excel(path)

    elif ext in [".pkl", ".pickle"]:
        data = pd.read_pickle(path)

    elif ext == ".parquet":
        data = pd.read_parquet(path)

    else:
        raise ValueError(f"Unsupported input format: {ext}")

    # Standardize tabular data
    if isinstance(data, pd.Series):
        data = data.to_frame()

    elif not isinstance(data, pd.DataFrame):
        data = pd.DataFrame(data)

    return data


def write_file(df, path):
    ext = path.suffix.lower()

    if ext == ".csv":
        df.to_csv(path, index=False)

    elif ext == ".parquet":
        df.to_parquet(path, index=False)

    elif ext == ".json":
        df.to_json(path, orient="records", indent=2)

    elif ext == ".jsonl":
        df.to_json(
            path,
            orient="records",
            lines=True
        )

    elif ext == ".xlsx":
        df.to_excel(path, index=False)

    elif ext in [".pkl", ".pickle"]:
        df.to_pickle(path)

    else:
        raise ValueError(f"Unsupported output format: {ext}")


def convert_file(input_path, output_path):
    input_path = Path(input_path)
    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    df = read_file(input_path)
    write_file(df, output_path)

    print(f"Converted: {input_path.name}")
    print(f"Output: {output_path}")


# Example usage
convert_file(
    "data/example.pkl",
    "converted/example.parquet"
)

# How to use it for different conversions
# You only change the two paths:
# Pickle to Parquet
convert_file("data/file.pkl", "output/file.parquet")

# CSV to Parquet
convert_file("data/file.csv", "output/file.parquet")

# JSON to CSV
convert_file("data/file.json", "output/file.csv")

# Excel to JSON
convert_file("data/file.xlsx", "output/file.json")

# Parquet to CSV
convert_file("data/file.parquet", "output/file.csv")