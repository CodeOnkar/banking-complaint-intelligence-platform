# 🏦 Banking Complaint Intelligence & Policy Analytics Platform

> **End-to-end data analytics project** built on 3,093,136 real CFPB consumer financial complaints (2011–2022).
> Demonstrates the full analytics lifecycle: ingestion → cleaning → SQL → EDA → NLP → ML → forecasting → dashboard → policy intelligence.

![Executive Summary Dashboard](screenshots/dashboard_executive_summary.png)

---

## 📌 Project Highlights

| Metric | Value |
|--------|-------|
| Dataset Size | **3,093,136 records × 18 columns** (~2 GB) |
| Analysis Period | **2011–2022 (11 years)** |
| Unique Companies | **6,566 financial institutions** |
| NLP Narratives | **1,111,330 consumer narratives analysed** |
| ML Accuracy | **80.52%** (TF-IDF + Logistic Regression) |
| 2024 Complaint Forecast | **~849,337** (range: 747K–951K) |
| Charts Generated | **18 dark-theme professional charts** |
| Target Use Case | **RBI Young Professional — Data Analytics & Policy Research** |

---

## 🗂️ Project Structure

```
d:\data analysis project\
│
├── 📊 complaints.csv\complaints.csv     ← Raw dataset (~2GB, 3.09M rows, NOT in repo — see Data Source)
│
├── 🐍 ANALYSIS SCRIPTS
│   ├── analysis_script.py               ← Initial EDA (superseded)
│   ├── analysis_phase2.py               ← Optimized aggregations
│   ├── analysis_nlp.py                  ← NLP pipeline
│   ├── generate_charts.py               ← Analytical chart generator
│   ├── generate_excel.py                ← Power BI Excel workbook
│   ├── ml_model.py                      ← ML complaint predictor
│   ├── ml_charts.py                     ← ML visualization charts
│   └── forecasting.py                   ← Volume forecast engine
│
├── 📓 Banking_Complaint_Intelligence.ipynb  ← Full Jupyter Notebook
├── 📁 Banking_Complaint_Intelligence.xlsx   ← 9-sheet Excel workbook
├── 🗄️ banking_complaints_SQL.sql            ← All analytical SQL queries
├── 🌐 dashboard.html                        ← Interactive 8-page dashboard
│
├── 📊 charts\                               ← 18 analytical PNG charts (150 DPI)
├── 🖼️ screenshots\                          ← Dashboard page captures (used in this README)
├── requirements.txt                         ← Python dependencies
└── LICENSE                                  ← MIT
```

---

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Download the dataset (see Data Source below) into complaints.csv/complaints.csv

# 3. Run analysis (in order)
python analysis_nlp.py        # EDA + NLP
python generate_charts.py     # Analytical charts
python generate_excel.py      # Excel workbook (9 sheets)
python ml_model.py            # Train complaint predictor
python forecasting.py         # 2023-2024 forecast

# 4. Open dashboard
start dashboard.html          # Interactive 8-page HTML dashboard

# 5. Open notebook
jupyter notebook Banking_Complaint_Intelligence.ipynb
```

### 💾 Data Source

The ~2GB raw CSV is **not included in this repo** (exceeds GitHub's file size limits). Download it from the public **[CFPB Consumer Complaint Database](https://www.consumerfinance.gov/data-research/consumer-complaints/)** and place it at `complaints.csv/complaints.csv`.

---

## 🖥️ Interactive Dashboard

The 8-page dashboard (`dashboard.html`) is a self-contained, dependency-free HTML/CSS/JS app — no server required, just open it in a browser.

| Page | Preview |
|------|---------|
| **Executive Summary** | ![Executive Summary](screenshots/dashboard_executive_summary.png) |
| **Complaint Trends** | ![Complaint Trends](screenshots/dashboard_complaint_trends.png) |
| **Geographic Analysis** | ![Geographic](screenshots/dashboard_geographic.png) |
| **Company Analysis** | ![Company Analysis](screenshots/dashboard_company_analysis.png) |
| **NLP Insights** | ![NLP Insights](screenshots/dashboard_nlp_insights.png) |
| **ML Model** | ![ML Model](screenshots/dashboard_ml_model.png) |
| **Forecasting** | ![Forecasting](screenshots/dashboard_forecasting.png) |
| **Policy Intelligence** | ![Policy Intelligence](screenshots/dashboard_policy_intelligence.png) |

---

## 📊 Section-by-Section Results

### Section 1 — Dataset Overview
- **3,093,136 rows** × 18 columns | 0 duplicates | Date range: 2011–2022
- **Missing values:** Narrative: 64.1% | Tags: 88.7% | State: 1.8%
- **Memory optimization:** `dtype='category'` + chunked loading (150K rows/batch)

### Section 2 — Business Understanding
- **6 stakeholder groups:** CFPB regulators, consumers, banks, credit bureaus, policymakers, researchers
- **4 regulatory use cases:** FCRA enforcement, FDCPA compliance, CRA monitoring, systemic risk detection
- **6 banking use cases:** Risk scoring, NPS benchmarking, product redesign, complaint routing, branch targeting, fraud detection

### Section 3A — Complaint Volume
| Year | Complaints | YoY Growth |
|------|-----------|------------|
| 2011 | 2,536 | — |
| 2019 | 277,324 | +7.8% |
| **2020** | **444,331** | **+60.2% (COVID spike)** |
| 2021 | 496,021 | +11.6% |
| **2022** | **679,185** | **+36.9% (record high)** |

### Section 3B — Top Products
| Rank | Product | Complaints | Share |
|------|---------|-----------|-------|
| 1 | Credit Reporting | 1,425,000 | **46.1%** |
| 2 | Debt Collection | 452,129 | 14.6% |
| 3 | Mortgage | 364,992 | 11.8% |
| 4 | Credit Card / Prepaid | 165,069 | 5.3% |
| 5 | Checking / Savings | 141,523 | 4.6% |

### Section 3E — Top Companies
| Rank | Company | Volume | Share |
|------|---------|--------|-------|
| 1 | **Equifax** | 529,638 | 17.1% |
| 2 | **TransUnion** | 435,158 | 14.1% |
| 3 | **Experian** | 406,953 | 13.2% |
> ⚠️ Big 3 credit bureaus = **44.3% of all US financial complaints**

### Section 4 — Service Quality
| KPI | Value |
|-----|-------|
| Timely Response Rate | **98.38%** |
| Consumer Dispute Rate | **19.31%** |
| Monetary Relief Rate | **4.0%** (only 122,975 compensated) |
| Worst timely rate | Wells Fargo: **96.2%** |
| Highest dispute rate | Ocwen Financial: **17.2%** |

### Section 5/6 — NLP Analysis
- **1,111,330 narratives** processed (35.9% of dataset)
- **Top keywords:** `reporting`, `payment`, `debt`, `loan`, `bank`, `accounts`
- **Top NLP Theme:** Credit Report Disputes — **37.9%** of narratives
- **Identity Theft theme:** 24.2% (269,309 narratives)

### Section 7 — Forecasting
| Scenario | 2023 | 2024 |
|----------|------|------|
| Conservative | 656,487 | 747,417 |
| **Base** | **746,008** | **849,337** |
| Optimistic | 835,529 | 951,258 |
> Projected: **3-million annual complaint milestone** by 2024 Q3

### Section 8 — ML Model
- **Algorithm:** TF-IDF (15K features, unigrams+bigrams) + Logistic Regression (lbfgs)
- **Training:** 202,361 samples | **Test:** 50,591 samples | **Accuracy: 80.52%**
- **Best classes:** Mortgage F1=0.92 | Student Loan F1=0.92 | Money Transfer F1=0.83
- **Live demo accuracy:** Confidence 88–96% on real consumer text

---

## 📈 Featured Charts

<table>
<tr>
<td width="50%"><img src="charts/chart1_yearly_trend.png" alt="Yearly Trend"/></td>
<td width="50%"><img src="charts/chart12_credit_reporting_crisis.png" alt="Credit Reporting Crisis"/></td>
</tr>
<tr>
<td width="50%"><img src="charts/chart15_forecast.png" alt="Forecast"/></td>
<td width="50%"><img src="charts/chart13_ml_accuracy.png" alt="ML Accuracy"/></td>
</tr>
</table>

All 18 charts are available in [`charts/`](charts/).

---

## 🏛️ Policy Recommendations (RBI Framing)

| # | Recommendation | Priority | Data Basis |
|---|---------------|----------|------------|
| 1 | **Credit Bureau Reform Act** — mandate 4th govt. bureau | 🔴 CRITICAL | 1.37M bureau complaints (44.3%) |
| 2 | **FCRA Timeline Reduction** 30→10 days | 🟡 HIGH | 79,448 deadline violations |
| 3 | **Emergency Financial Relief Protocol** | 🟡 HIGH | +60.2% COVID spike (2020) |
| 4 | **FDCPA Digital Enforcement** — AI call monitoring | 🟢 MEDIUM | 201,610 harassment narratives |
| 5 | **Minimum Compensation Standard** | 🟡 HIGH | 96% consumers get no monetary relief |

---

## 💼 Resume Bullet Points

```
Banking Complaint Intelligence & Policy Analytics Platform
(Python · SQL · NLP · scikit-learn · Power BI)

• Engineered chunked ETL pipeline (Pandas, 150K rows/batch) to process 3,093,136
  CFPB complaints across 18 dimensions, reducing peak RAM by ~60% via dtype optimization

• Identified Big 3 credit bureaus (Equifax/TransUnion/Experian) account for 44.3%
  (1.37M) of all US financial complaints — with Credit Reporting surging +357% (2018–2022)

• Benchmarked 6,566 financial institutions on timely response, dispute rate, and
  monetary relief; flagged Wells Fargo (96.2% timely) and Ocwen (17.2% dispute rate)
  as high-priority regulatory targets

• Built NLP pipeline on 1,111,330 consumer narratives — tokenization, stopword removal,
  keyword extraction (40 terms), 10 complaint themes; Credit Disputes = 37.9% of all text

• Developed TF-IDF + Logistic Regression complaint classifier (80.52% accuracy, 10 classes,
  202K training samples, 15K features); real-time predictions at 88–96% confidence

• Built trend decomposition forecasting model projecting 746K complaints in 2023
  and 849K in 2024 — identifying October as peak month (+12.4% seasonal index)

• Generated 5 RBI-framed policy recommendations backed by quantified evidence
  including proposed Credit Bureau Reform Act and Emergency Relief Protocol

• Delivered an 8-page interactive HTML dashboard, Jupyter notebook, 9-sheet Excel
  workbook, SQL scripts, ML model, 18 charts, and an 11-section policy report
```

---

## 🎯 RBI Interview Quick Reference

**30-Second Pitch:**
> "I built an end-to-end analytics platform on 3 million real CFPB banking complaints. I engineered memory-efficient data pipelines, performed deep EDA across 6,566 companies and 11 years, built NLP models on over a million consumer narratives, trained an ML complaint classifier at 80% accuracy, and developed forecasting models projecting complaint volumes through 2024. The analysis revealed that three credit bureaus generate 44% of all US financial complaints — a systemic failure I used to propose five RBI-aligned policy reforms."

**Key Numbers to Remember:**
- `3,093,136` total records | `6,566` companies | `11` years
- `44.3%` Big 3 bureaus | `46.1%` credit reporting share
- `+60.2%` COVID spike (2020) | `+357%` credit reporting growth (2018–2022)
- `98.38%` timely response | `4.0%` monetary relief | `19.31%` dispute rate
- `1,111,330` NLP narratives | `80.52%` ML accuracy
- `746,008` forecast 2023 | `849,337` forecast 2024

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Data Ingestion | Python · Pandas (chunked, 150K/batch) |
| Storage | PostgreSQL (SQL scripts provided) |
| EDA & Analytics | Pandas · NumPy · vectorized operations |
| Visualization | Matplotlib · Seaborn |
| NLP | Regex · Counter · custom tokenizer |
| Machine Learning | scikit-learn · TF-IDF · Logistic Regression |
| Forecasting | NumPy · trend decomposition · seasonal indexing |
| Dashboard | Vanilla HTML/CSS/JS (8-page, fully interactive) |
| Reporting | Markdown · openpyxl (9-sheet Excel) |

---

## 📄 License

Released under the [MIT License](LICENSE).

*Dataset: CFPB Consumer Financial Complaint Database (public) · All statistics computed from real data*
