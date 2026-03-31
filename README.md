# Hospital Patient Readmission Analysis

A data analytics project analysing 30-day readmission patterns across 130,000 diabetic patient encounters in US hospitals (1999–2008). Built to demonstrate end-to-end analytical skills: SQL, Python EDA, and BI dashboard creation.

---

## Problem Statement

Unplanned 30-day hospital readmissions cost the US healthcare system over $26 billion annually. This project identifies which patient demographics, clinical factors, and hospital operational patterns are most strongly associated with early readmission — providing actionable insights for hospital administrators.

---

## Dataset

**Source:** [Diabetes 130-US Hospitals for Years 1999–2008](https://www.kaggle.com/datasets/brandao/diabetes) (Kaggle)

| Property | Value |
|---|---|
| Records | ~130,000 patient encounters |
| Features | 50 columns (demographics, diagnoses, medications, outcomes) |
| Target variable | `readmitted` — `<30` / `>30` / `NO` |
| License | CC0 Public Domain |

---

## Project Structure

```
hospital-readmission-analysis/
│
├── data/
│   └── diabetic_data.csv           # Raw dataset (download from Kaggle)
│
├── sql/
│   └── readmission_analysis.sql    # 15 business analysis queries
│
├── notebooks/
│   └── readmission_eda.py          # Python EDA (run as Jupyter notebook)
│
├── dashboard/
│   └── readmission_dashboard.pbix  # Power BI dashboard file
│
├── outputs/
│   ├── 01_missing_values.png
│   ├── 02_readmission_distribution.png
│   ├── 03_readmission_by_age.png
│   ├── 04_prior_visits_readmission.png
│   ├── 05_top_diagnoses.png
│   ├── 06_correlation_heatmap.png
│   ├── 07_stay_duration.png
│   └── 08_medication_effect.png
│
└── README.md
```

---

## Key Findings

1. **Overall 30-day readmission rate is ~11.2%** — consistent with national averages for diabetic patients.
2. **Patients aged 70–80 have the highest readmission rate**, nearly 2× that of patients under 40.
3. **Number of prior inpatient visits is the strongest predictor** — patients with 3+ prior admissions have a readmission rate above 20%.
4. **ICD-9 code 428 (Heart Failure) and 414 (Coronary Artery Disease)** appear in the top readmission-causing diagnoses despite broad diabetes focus.
5. **Patients discharged to short-term hospitals or skilled nursing facilities** have higher readmission rates than those discharged home with health services.
6. **Patients whose diabetes medication was changed** during admission show a lower readmission rate — suggesting active medication management reduces risk.

---

## Tools & Stack

| Tool | Usage |
|---|---|
| Python 3.x | Data cleaning, EDA, visualisation |
| Pandas | Data manipulation |
| Matplotlib / Seaborn | Charts and plots |
| SQL (SQLite / PostgreSQL) | Data exploration and aggregation |
| Power BI | Interactive dashboard |
| Excel | Quick pivot table exploration |

---

## How to Run

### Python EDA

```bash
# Install dependencies
pip install pandas numpy matplotlib seaborn

# Place diabetic_data.csv in the project root, then run:
jupyter notebook notebooks/readmission_eda.py
# or
python notebooks/readmission_eda.py
```

### SQL Queries

```bash
# Using SQLite
sqlite3 readmission.db
.mode csv
.import diabetic_data.csv diabetic_data
.read sql/readmission_analysis.sql

# Or load into PostgreSQL and run queries in pgAdmin / DBeaver
```

### Power BI Dashboard

Open `dashboard/readmission_dashboard.pbix` in Power BI Desktop.
Connect to `diabetic_data.csv` as the data source.

---

## Dashboard Preview

The Power BI dashboard contains:
- **4 KPI cards** — Total patients, 30-day readmission rate, avg hospital stay, avg medications
- **Readmission by age group** — clustered bar chart
- **Readmission by primary diagnosis** — horizontal bar chart (top 10)
- **Readmission by discharge type** — column chart
- **Slicers** — filter by gender, age group, admission type

---

## Business Recommendations

Based on the analysis:

1. **Target high-frequency patients** — Patients with 3+ prior inpatient visits should be flagged for enhanced post-discharge follow-up programs.
2. **Prioritise elderly patients (70–80)** — Dedicated care coordination for this group could reduce readmissions by an estimated 15–20%.
3. **Review discharge-to-home protocols** — Patients sent home without home health services show disproportionately high readmission rates.
4. **Active diabetes medication management** — Patients whose medication was adjusted during admission have better readmission outcomes; this should be standard protocol.

---

## Author

**[Your Name]**
[LinkedIn](https://linkedin.com/in/yourprofile) · [Portfolio](https://yourportfolio.com)

---

## License

This project is open source under the [MIT License](LICENSE).
The dataset is CC0 (public domain) via Kaggle.
