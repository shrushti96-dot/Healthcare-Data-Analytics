"""Healthcare Data Analytics — Interactive ETL, Data Quality & Admissions Dashboard."""

import os

import plotly.express as px
import streamlit as st

from src.etl_pipeline import clean_and_transform, compute_analytics_summary, load_raw_dataset

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(ROOT_DIR, "data", "healthcare_dataset_1000.csv")

st.set_page_config(
    page_title="Healthcare Data Analytics Dashboard",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        .stApp { background-color: #0b1120; color: #e2e8f0; }
        .hc-banner {
            background: linear-gradient(135deg, #0f172a 0%, #172554 100%);
            border: 1px solid #1e3a8a;
            border-radius: 8px;
            padding: 1rem 1.4rem;
            margin-bottom: 1rem;
        }
        .hc-card {
            background: #111827;
            border: 1px solid #1f2937;
            border-radius: 6px;
            padding: 0.75rem 1rem;
        }
        .hc-label { font-size: 0.72rem; color: #94a3b8; text-transform: uppercase; }
        .hc-val { font-size: 1.45rem; font-weight: 700; color: #f8fafc; margin-top: 0.1rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hc-banner">
        <h1 style="margin:0; font-size:1.6rem; color:#f8fafc;">Healthcare Admissions & Billing Data Analytics</h1>
        <p style="margin:0.25rem 0 0; font-size:0.84rem; color:#93c5fd;">
            Automated ETL Cleaning · Date-Order Integrity Auditing · Clinical & Financial Exploratory Analytics
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def load_cleaned():
    raw = load_raw_dataset(DATA_PATH)
    cleaned, quality = clean_and_transform(raw)
    return cleaned, quality


df, quality_report = load_cleaned()

with st.sidebar:
    st.header("Cohort Filters")
    depts = sorted(df["Department"].unique().tolist())
    sel_depts = st.multiselect("Department", depts, default=depts)

    diseases = sorted(df["Disease"].unique().tolist())
    sel_diseases = st.multiselect("Diagnosis", diseases, default=diseases)

    genders = sorted(df["Gender"].unique().tolist())
    sel_genders = st.multiselect("Gender", genders, default=genders)

    ins_opts = sorted(df["Insurance"].unique().tolist())
    sel_ins = st.multiselect("Insurance Coverage", ins_opts, default=ins_opts)

    age_min, age_max = int(df["Age"].min()), int(df["Age"].max())
    sel_age = st.slider("Age Range", age_min, age_max, (age_min, age_max))

    exclude_date_anomalies = st.checkbox("Exclude Date-Order Anomalies (Discharge < Admission)", value=False)

mask = (
    df["Department"].isin(sel_depts)
    & df["Disease"].isin(sel_diseases)
    & df["Gender"].isin(sel_genders)
    & df["Insurance"].isin(sel_ins)
    & df["Age"].between(sel_age[0], sel_age[1])
)
if exclude_date_anomalies:
    mask = mask & (~df["Date_Order_Anomaly"])

fdf = df[mask].copy()
summary = compute_analytics_summary(fdf, quality_report)
kpis = summary.get("kpis", {})

if fdf.empty:
    st.warning("No patient records match the active filters.")
    st.stop()

# KPI Row
c1, c2, c3, c4, c5 = st.columns(5)
c1.markdown(f'<div class="hc-card"><div class="hc-label">Admissions</div><div class="hc-val">{kpis["total_admissions"]}</div></div>', unsafe_allow_html=True)
c2.markdown(f'<div class="hc-card"><div class="hc-label">Mean Bill Amount</div><div class="hc-val" style="color:#38bdf8;">{kpis["mean_bill"]:,.0f}</div></div>', unsafe_allow_html=True)
c3.markdown(f'<div class="hc-card"><div class="hc-label">Insured Cohort</div><div class="hc-val" style="color:#10b981;">{kpis["insured_pct"]}%</div></div>', unsafe_allow_html=True)
c4.markdown(f'<div class="hc-card"><div class="hc-label">Mean Valid Stay</div><div class="hc-val">{kpis["mean_valid_los_days"]} d</div></div>', unsafe_allow_html=True)
c5.markdown(f'<div class="hc-card"><div class="hc-label">Date Anomalies Flagged</div><div class="hc-val" style="color:#f59e0b;">{int(fdf["Date_Order_Anomaly"].sum())}</div></div>', unsafe_allow_html=True)

st.write("")

# Charts Row 1
g1, g2 = st.columns(2)
with g1:
    st.subheader("Admissions by Diagnosis & Department")
    diag_df = fdf.groupby(["Disease", "Department"]).size().reset_index(name="Admissions")
    fig1 = px.bar(diag_df, x="Admissions", y="Disease", color="Department", orientation="h", template="plotly_dark")
    fig1.update_layout(paper_bgcolor="#111827", plot_bgcolor="#111827", font=dict(color="#e2e8f0"), height=320, margin=dict(l=20, r=20, t=15, b=20))
    st.plotly_chart(fig1, use_container_width=True)

with g2:
    st.subheader("Billing Distribution by Diagnosis & Insurance")
    fig2 = px.box(fdf, x="Disease", y="Bill_Amount", color="Insurance", template="plotly_dark")
    fig2.update_layout(paper_bgcolor="#111827", plot_bgcolor="#111827", font=dict(color="#e2e8f0"), height=320, margin=dict(l=20, r=20, t=15, b=20))
    st.plotly_chart(fig2, use_container_width=True)

# Charts Row 2
g3, g4 = st.columns(2)
with g3:
    st.subheader("Monthly Admissions Trend")
    monthly = fdf.groupby("Admission_Month").size().reset_index(name="Admissions").sort_values("Admission_Month")
    fig3 = px.line(monthly, x="Admission_Month", y="Admissions", markers=True, template="plotly_dark")
    fig3.update_layout(paper_bgcolor="#111827", plot_bgcolor="#111827", font=dict(color="#e2e8f0"), height=290, margin=dict(l=20, r=20, t=15, b=20))
    st.plotly_chart(fig3, use_container_width=True)

with g4:
    st.subheader("Age & Gender Cohort Breakdown")
    fig4 = px.histogram(fdf, x="Age", color="Gender", nbins=18, barmode="stack", template="plotly_dark")
    fig4.update_layout(paper_bgcolor="#111827", plot_bgcolor="#111827", font=dict(color="#e2e8f0"), height=290, margin=dict(l=20, r=20, t=15, b=20))
    st.plotly_chart(fig4, use_container_width=True)

# Data Quality Audit & Table
with st.expander("ETL Data Quality Audit Summary", expanded=True):
    st.json(quality_report)

st.subheader("Cleaned Patient Records Preview")
show_cols = [
    "Patient_ID", "Age", "Age_Group", "Gender", "Department",
    "Disease", "Admission_Date", "Discharge_Date", "Length_of_Stay_Days",
    "Bill_Amount", "Insurance", "Date_Order_Anomaly",
]
st.dataframe(fdf[show_cols].head(200), use_container_width=True, hide_index=True)

export_cols = [c for c in fdf.columns if not c.endswith("_dt")]
st.download_button(
    "Download Filtered Cleaned Dataset (CSV)",
    data=fdf[export_cols].to_csv(index=False).encode("utf-8"),
    file_name="cleaned_healthcare_filtered.csv",
    mime="text/csv",
)
