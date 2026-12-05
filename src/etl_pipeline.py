"""Healthcare Data Engineering ETL pipeline: validation, cleaning, feature engineering, and summary metrics."""

import json
import os
from typing import Any, Dict, Tuple

import numpy as np
import pandas as pd

EXPECTED_COLUMNS = [
    "Patient_ID",
    "Name",
    "Age",
    "Gender",
    "Department",
    "Disease",
    "Doctor",
    "Admission_Date",
    "Discharge_Date",
    "Bill_Amount",
    "City",
    "Insurance",
]


def load_raw_dataset(csv_path: str) -> pd.DataFrame:
    """Loads the raw healthcare CSV and validates required columns."""
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Dataset not found at {csv_path}")

    df = pd.read_csv(csv_path)
    missing = [col for col in EXPECTED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns in dataset: {missing}")
    return df


def clean_and_transform(df_raw: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Cleans raw admissions data, handles missing values, audits date ordering,
    engineers analytical features, and returns a data-quality report.
    """
    initial_rows = int(len(df_raw))
    df = df_raw.drop_duplicates().copy()
    duplicates_removed = initial_rows - int(len(df))

    # Numeric coercion and imputation
    df["Age"] = pd.to_numeric(df["Age"], errors="coerce")
    age_missing = int(df["Age"].isna().sum())
    df["Age"] = df["Age"].fillna(df["Age"].median()).clip(lower=0, upper=120).astype(int)

    df["Bill_Amount"] = pd.to_numeric(df["Bill_Amount"], errors="coerce")
    bill_missing = int(df["Bill_Amount"].isna().sum())
    df["Bill_Amount"] = df["Bill_Amount"].fillna(df["Bill_Amount"].mean()).round(2)

    # Categorical normalization
    for col, fallback in [
        ("Gender", "Unknown"),
        ("Disease", "Not Specified"),
        ("Department", "General Medicine"),
        ("Insurance", "No"),
        ("City", "Unknown"),
    ]:
        df[col] = df[col].fillna(fallback).astype(str).str.strip()

    # Date parsing & consistency audit
    df["Admission_Date_dt"] = pd.to_datetime(df["Admission_Date"], errors="coerce")
    df["Discharge_Date_dt"] = pd.to_datetime(df["Discharge_Date"], errors="coerce")
    df["Date_Order_Anomaly"] = df["Discharge_Date_dt"] < df["Admission_Date_dt"]

    raw_los = (df["Discharge_Date_dt"] - df["Admission_Date_dt"]).dt.days
    df["Length_of_Stay_Days"] = np.where(df["Date_Order_Anomaly"] | raw_los.isna(), np.nan, raw_los)

    # Analytical dimensions
    df["Admission_Month"] = df["Admission_Date_dt"].dt.to_period("M").astype(str)
    df["Age_Group"] = pd.cut(
        df["Age"],
        bins=[-1, 17, 35, 55, 120],
        labels=["0-17 (Pediatric)", "18-35 (Young Adult)", "36-55 (Adult)", "56+ (Senior)"],
    ).astype(str)

    quality_report = {
        "initial_rows": initial_rows,
        "cleaned_rows": int(len(df)),
        "duplicates_removed": duplicates_removed,
        "age_imputed": age_missing,
        "bill_amount_imputed": bill_missing,
        "date_order_anomalies": int(df["Date_Order_Anomaly"].sum()),
        "valid_stay_records": int(df["Length_of_Stay_Days"].notna().sum()),
    }
    return df, quality_report


def compute_analytics_summary(df: pd.DataFrame, quality_report: Dict[str, Any]) -> Dict[str, Any]:
    """Computes verified analytical KPIs and group aggregations from cleaned data."""
    if df.empty:
        return {"quality": quality_report, "kpis": {}}

    top_disease = df["Disease"].value_counts().idxmax()
    top_dept = df["Department"].value_counts().idxmax()
    disease_avg_bill = df.groupby("Disease")["Bill_Amount"].mean().round(2).sort_values(ascending=False)

    return {
        "quality": quality_report,
        "kpis": {
            "total_admissions": int(len(df)),
            "total_billing": round(float(df["Bill_Amount"].sum()), 2),
            "mean_bill": round(float(df["Bill_Amount"].mean()), 2),
            "median_bill": round(float(df["Bill_Amount"].median()), 2),
            "mean_age": round(float(df["Age"].mean()), 1),
            "insured_pct": round(float((df["Insurance"] == "Yes").mean() * 100.0), 1),
            "mean_valid_los_days": round(float(df["Length_of_Stay_Days"].dropna().mean()), 1)
            if df["Length_of_Stay_Days"].notna().any()
            else 0.0,
            "top_disease": str(top_disease),
            "top_department": str(top_dept),
            "highest_avg_bill_disease": str(disease_avg_bill.index[0]),
            "highest_avg_bill_value": float(disease_avg_bill.iloc[0]),
        },
        "disease_counts": {str(k): int(v) for k, v in df["Disease"].value_counts().to_dict().items()},
        "gender_counts": {str(k): int(v) for k, v in df["Gender"].value_counts().to_dict().items()},
        "department_counts": {str(k): int(v) for k, v in df["Department"].value_counts().to_dict().items()},
    }


def run_etl_pipeline(
    input_csv: str,
    cleaned_csv: str,
    summary_json: str,
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """Executes the full ETL pipeline and writes cleaned CSV and summary JSON."""
    raw_df = load_raw_dataset(input_csv)
    cleaned_df, quality = clean_and_transform(raw_df)
    summary = compute_analytics_summary(cleaned_df, quality)

    os.makedirs(os.path.dirname(os.path.abspath(cleaned_csv)), exist_ok=True)
    os.makedirs(os.path.dirname(os.path.abspath(summary_json)), exist_ok=True)

    export_cols = [c for c in cleaned_df.columns if not c.endswith("_dt")]
    cleaned_df[export_cols].to_csv(cleaned_csv, index=False)

    with open(summary_json, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)

    return cleaned_df, summary


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    in_path = os.path.join(root, "data", "healthcare_dataset_1000.csv")
    out_csv = os.path.join(root, "data", "cleaned_healthcare_dataset.csv")
    out_json = os.path.join(root, "outputs", "analytics_summary.json")
    _, res = run_etl_pipeline(in_path, out_csv, out_json)
    print(json.dumps(res, indent=2))
