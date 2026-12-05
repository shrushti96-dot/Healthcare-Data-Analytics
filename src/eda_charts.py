"""Generates static EDA visualization PNG charts from cleaned healthcare data."""

import os
from typing import List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns


def generate_eda_charts(df: pd.DataFrame, output_dir: str) -> List[str]:
    """Generates and saves 4 analytical PNG charts into output_dir."""
    os.makedirs(output_dir, exist_ok=True)
    sns.set_theme(style="darkgrid")
    saved_paths: List[str] = []

    # 1. Disease Frequency
    p1 = os.path.join(output_dir, "disease_frequency.png")
    plt.figure(figsize=(9, 4.8))
    order = df["Disease"].value_counts().index
    sns.countplot(data=df, y="Disease", order=order, hue="Disease", palette="viridis", legend=False)
    plt.title("Patient Admissions by Disease")
    plt.xlabel("Number of Admissions")
    plt.ylabel("Diagnosis")
    plt.tight_layout()
    plt.savefig(p1, dpi=150)
    plt.close()
    saved_paths.append(p1)

    # 2. Average Bill Amount by Disease
    p2 = os.path.join(output_dir, "avg_bill_by_disease.png")
    plt.figure(figsize=(9, 4.8))
    avg_bill = df.groupby("Disease")["Bill_Amount"].mean().sort_values()
    avg_bill.plot(kind="barh", color="#0ea5e9")
    plt.title("Mean Hospital Billing by Diagnosis")
    plt.xlabel("Mean Bill Amount")
    plt.ylabel("Diagnosis")
    plt.tight_layout()
    plt.savefig(p2, dpi=150)
    plt.close()
    saved_paths.append(p2)

    # 3. Age & Gender Distribution
    p3 = os.path.join(output_dir, "age_gender_distribution.png")
    plt.figure(figsize=(9, 4.8))
    sns.histplot(data=df, x="Age", hue="Gender", bins=18, multiple="stack", palette="Set2")
    plt.title("Patient Age Distribution by Gender")
    plt.xlabel("Age (Years)")
    plt.ylabel("Patient Count")
    plt.tight_layout()
    plt.savefig(p3, dpi=150)
    plt.close()
    saved_paths.append(p3)

    # 4. Monthly Admissions Trend
    p4 = os.path.join(output_dir, "monthly_admissions_trend.png")
    monthly = df.groupby("Admission_Month").size().sort_index()
    plt.figure(figsize=(10, 4.5))
    monthly.plot(kind="line", marker="o", color="#10b981", linewidth=2)
    plt.title("Monthly Hospital Admissions Trend")
    plt.xlabel("Admission Month")
    plt.ylabel("Admissions")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(p4, dpi=150)
    plt.close()
    saved_paths.append(p4)

    return saved_paths


if __name__ == "__main__":
    from src.etl_pipeline import run_etl_pipeline

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cleaned_df, _ = run_etl_pipeline(
        os.path.join(root, "data", "healthcare_dataset_1000.csv"),
        os.path.join(root, "data", "cleaned_healthcare_dataset.csv"),
        os.path.join(root, "outputs", "analytics_summary.json"),
    )
    paths = generate_eda_charts(cleaned_df, os.path.join(root, "outputs"))
    print("Generated charts:", paths)
