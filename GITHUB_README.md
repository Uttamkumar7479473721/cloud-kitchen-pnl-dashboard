# Cloud Kitchen P&L Analytics Dashboard

An interactive dashboard built with Python and Streamlit to analyze Profit & Loss performance of cloud kitchen stores across multiple cities and months.

---

## Project Overview

This project involves end-to-end data analysis and dashboard development on a cloud kitchen company's financial dataset. The dataset covers **2,100+ records** across **344 kitchen stores**, **5 cities**, and **6 months** (Oct 2023 – Mar 2024).

The goal was to build two interactive dashboards — one for Kitchen Level PNL and one for Variance (food wastage) analysis — with dynamic filters and real-time chart updates.

---

## Tech Stack

| Tool | Purpose |
|---|---|
| Python 3.11+ | Core language |
| Pandas | Data manipulation & pivot tables |
| Streamlit | Interactive dashboard UI |
| Plotly | Charts and heatmaps |
| Jupyter Notebook | EDA and analysis |
| OpenPyXL | Excel file reading |
| Matplotlib | Styled dataframe gradients |

---

## Dashboard Features

### Dashboard 1 — Kitchen Level PNL
- **10+ filters** including Store, Month, City, Zone
- **Cohort-based filters** — Revenue Cohort, CM Cohort, EBITDA Category, EBITDA Cohort
- **Range sliders** for Net Revenue, EBITDA, CM, GM%, CM%
- **Dynamic pivot table** — Store × Month for any selected metric
- **Charts** — Revenue trend, EBITDA% by city, GM% trend by city, Revenue cohort distribution

### Dashboard 2 — Variance Level PNL
- **Variance category filter** — buckets based on food wastage % of revenue
- **Sub-dashboard 1** — Avg Variance % by Revenue Category × Month (pivot table + heatmap)
- **Sub-dashboard 2** — Store count by Revenue Bucket × Month (pivot table + stacked bar)

### Bonus Insights
- EBITDA positive vs negative store trend
- Discount% vs GM% city-level correlation
- Top 10 stores by avg EBITDA%
- Food wastage trend by zone
- Key business findings summary

---

## Key Metrics Calculated

These metrics were not in raw data — calculated during feature engineering:

```python
GM%       = Gross Margin / Net Revenue × 100
CM        = Gross Margin - Variance (food wastage)
CM%       = CM / Net Revenue × 100
EBITDA%   = Kitchen EBITDA / Net Revenue × 100
VARIANCE% = Variance / Net Revenue × 100
```

---

## Performance Optimization

Used `@st.cache_data` to prevent data reload on every user interaction. Streamlit reruns the entire script on each filter change — caching ensures the Excel file is read only once and stored in memory.

```python
@st.cache_data
def load_data():
    df = pd.read_excel("data.xlsx", header=1)
    ...
    return df
```

---

## Key Findings

- **344 unique kitchen stores** across Bangalore, Mumbai, Pune, Hyderabad, Ahmedabad
- **Bangalore** leads with highest average EBITDA%
- **Food wastage is well controlled** — all stores below 2% variance
- **EBITDA negative stores exist** across months — need operational review
- **Majority of stores** fall in the high revenue cohort (>40 lacs/month)
- **Discount% does not significantly hurt GM%** at city level

---

## How to Run

**1. Clone the repo**
```bash
git clone https://github.com/Uttamkumar/cloud-kitchen-pnl-dashboard
cd cloud-kitchen-pnl-dashboard
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Add your data file**

Place your `data.xlsx` file in the project folder.
Update the filename in `dashboard.py` if needed:
```python
df = pd.read_excel("your_file.xlsx", header=1)
```

**4. Run the dashboard**
```bash
streamlit run dashboard.py
```

Opens at `http://localhost:8501`

**5. Run the notebook**

Open `analysis.ipynb` in VS Code or Jupyter and run all cells.

---

## Project Structure

```
cloud-kitchen-pnl-dashboard/
│
├── dashboard.py        # Streamlit app — Dashboard 1, 2 & Bonus
├── analysis.ipynb      # Jupyter notebook — EDA & insights
├── requirements.txt    # Package versions
├── .gitignore          # Excludes data files
└── README.md           # This file
```

---

## Package Versions

```
pandas==2.2.2
numpy==1.26.4
streamlit==1.35.0
plotly==5.22.0
openpyxl==3.1.2
matplotlib==3.9.0
```

---

## Author

**Uttam Kumar**  
AI Data Analyst | Python | Power BI | Streamlit | AML Domain  
📧 uttamkumar20143055@gmail.com  
🔗 [LinkedIn](https://www.linkedin.com/in/uttam-kumar-62836924b/) | [GitHub](https://github.com/Uttamkumar7479473721)