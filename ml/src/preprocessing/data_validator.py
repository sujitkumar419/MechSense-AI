import pandas as pd


def validate_dataset(df: pd.DataFrame) -> dict:
    required_columns = [
        "UDI",
        "Product ID",
        "Type",
        "Air temperature [K]",
        "Process temperature [K]",
        "Rotational speed [rpm]",
        "Torque [Nm]",
        "Tool wear [min]",
        "Machine failure",
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    return {
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "missing_values": int(df.isnull().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "duplicate_udi": int(df["UDI"].duplicated().sum()),
        "invalid_target_values": int(
            (~df["Machine failure"].isin([0, 1])).sum()
        ),
        "is_valid": bool(
            df.isnull().sum().sum() == 0
            and df.duplicated().sum() == 0
            and df["UDI"].is_unique
            and df["Machine failure"].isin([0, 1]).all()
        ),
    }
