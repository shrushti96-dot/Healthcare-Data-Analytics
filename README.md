<div align="center">
  <img src="assets/banner.png" alt="Healthcare Data Analytics Banner" width="100%" />
</div>

# Healthcare Data Analytics — Hospital Admissions ETL & Clinical Dashboard

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=flat&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-Data%20ETL-150458?style=flat&logo=pandas&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-Interactive%20Charts-3F4F75?style=flat&logo=plotly&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.30+-FF4B4B?style=flat&logo=streamlit&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-10B981?style=flat)

**Healthcare Data Analytics** is a Python data engineering and exploratory analytics project that transforms raw hospital patient admission records into validated, audit-tagged datasets, reproducible static visualizations, and an interactive Streamlit clinical and financial dashboard.

---

## Problem Statement

Hospital admissions exports often contain inconsistent date records, missing demographic attributes, and schema drift that distort downstream KPIs. Without an automated Extract-Transform-Load (ETL) validation layer, analysts risk reporting inaccurate length-of-stay averages and billing summaries.

## Proposed Solution

This repository implements an end-to-end Python ETL pipeline (`src/etl_pipeline.py`) paired with automated chart generation (`src/eda_charts.py`) and an interactive Streamlit explorer (`app.py`):
- Validates schemas and coerces numeric/date fields safely with relative paths.
- Audits date consistency (`Discharge_Date < Admission_Date`) and flags anomalies rather than silently computing negative stays.
- Computes verified cohort KPIs and exports cleaned CSV and JSON audit summaries.

---

## Key Features

- **Schema & Type Validation (`src/etl_pipeline.py`):** Verifies all 12 expected clinical/billing columns and normalizes `Age`, `Bill_Amount`, `Gender`, `Disease`, `Department`, and `Insurance`.
- **Date-Order Integrity Auditing:** Detects and flags `Date_Order_Anomaly` rows where discharge precedes admission so `Length_of_Stay_Days` is computed strictly on valid stays.
- **Feature Engineering:** Derives `Age_Group` cohorts (`0-17`, `18-35`, `36-55`, `56+`) and `Admission_Month` time buckets.
- **Automated EDA Charts (`src/eda_charts.py`):** Generates publication-ready Matplotlib/Seaborn charts in `outputs/`.
- **Interactive Analytics Dashboard (`app.py`):** Filter admissions by Department, Diagnosis, Gender, Insurance status, Age range, and date-anomaly exclusion, with CSV export.

---

## System Architecture

<div align="center">
  <img src="assets/architecture.png" alt="Healthcare Data Analytics Architecture" width="100%" />
</div>

```mermaid
flowchart LR
    Raw["Raw Admissions CSV<br/>(data/healthcare_dataset_1000.csv)"] --> Val["Schema & Type Validation<br/>(src/etl_pipeline.py)"]
    Val --> Clean["Cleaning & Imputation<br/>(Age, Bill_Amount, Categorical Normalization)"]
    Clean --> Audit["Date Consistency Audit<br/>(Flag Discharge < Admission, Derive Stay Days)"]
    Audit --> OutCSV["Cleaned CSV & Summary JSON<br/>(data/cleaned_healthcare_dataset.csv)"]
    Audit --> Static["Static EDA Charts<br/>(src/eda_charts.py -> outputs/*.png)"]
    Audit --> Dash["Interactive Streamlit Dashboard<br/>(app.py + Plotly)"]
```

---

## Verified Dataset Audit & Insights

Executed against the 1,000-record dataset (`data/healthcare_dataset_1000.csv`):

| Metric | Verified Result |
| :--- | :--- |
| **Total Records Processed** | 1,000 admissions (0 exact duplicates) |
| **Date-Order Anomalies Flagged** | **243 records** (`Discharge_Date < Admission_Date`) |
| **Valid Length-of-Stay Records** | 757 records (mean stay: **281.0 days**) |
| **Mean / Median Bill Amount** | **102,286.51** / **105,159.49** |
| **Top Diagnoses** | Hypertension (`139`), Asthma (`132`), Cancer (`132`), Arthritis (`131`) |
| **Top Departments** | Orthopedics (`175`), Oncology (`175`), General Medicine (`171`) |
| **Gender Distribution** | Female (`354`), Other (`343`), Male (`303`) |
| **Insurance Coverage** | Insured: `49.3%` (`493` Yes / `507` No) |

---

## Screenshots & Generated Visualizations

### Interactive Streamlit Analytics Dashboard
![Healthcare Analytics Dashboard](assets/analytics_dashboard.png)

### Automated ETL Visualizations
| Admissions by Diagnosis | Mean Billing by Diagnosis |
| :---: | :---: |
| ![Disease Frequency](outputs/disease_frequency.png) | ![Average Bill by Disease](outputs/avg_bill_by_disease.png) |

---

## Project Structure

```text
Healthcare-Data-Analytics/
├── app.py                              # Interactive Streamlit & Plotly analytics dashboard
├── requirements.txt                    # Python dependencies
├── .gitignore
├── .github/workflows/ci.yml            # Automated CI tests & ETL verification
├── LICENSE                             # MIT License
├── src/
│   ├── __init__.py
│   ├── etl_pipeline.py                 # Schema validation, cleaning, date audit & KPI export
│   └── eda_charts.py                   # Automated Matplotlib/Seaborn PNG chart generator
├── data/
│   ├── healthcare_dataset_1000.csv     # Raw 1,000-record admissions dataset
│   └── cleaned_healthcare_dataset.csv  # Cleaned dataset with Length_of_Stay_Days & flags
├── outputs/
│   ├── analytics_summary.json          # Verified KPIs & data quality report
│   ├── disease_frequency.png
│   ├── avg_bill_by_disease.png
│   ├── age_gender_distribution.png
│   └── monthly_admissions_trend.png
├── assets/                             # Banner & verified dashboard screenshot
└── tests/
    └── test_healthcare_etl.py          # ETL, data quality & chart generation tests
```

---

## Installation & Usage

```bash
git clone https://github.com/shrushti96-dot/Healthcare-Data-Analytics.git
cd Healthcare-Data-Analytics
pip install -r requirements.txt
```

### Run Unit Tests
```bash
python -m unittest discover -s tests -v
```

### Run ETL Pipeline & Generate Charts
```bash
python -m src.etl_pipeline
python -m src.eda_charts
```

### Launch Interactive Dashboard
```bash
python -m streamlit run app.py
```

---

## Limitations & Future Enhancements

- **Synthetic Dataset:** `healthcare_dataset_1000.csv` is synthetic training data; the 243 records where discharge precedes admission highlight why automated ETL date auditing is essential before clinical modeling.
- **Future Work:** Add DuckDB/PostgreSQL warehouse loading, automated outlier detection on billing amounts, and scheduled pipeline runs.

---

## Contributor & License

- **Author:** Shrushti Shinde ([`shrushti96-dot`](https://github.com/shrushti96-dot))
- **License:** [MIT License](LICENSE)
