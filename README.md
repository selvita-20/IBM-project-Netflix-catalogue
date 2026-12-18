# 🎬 Netflix Titles — Data Analysis & Dashboard

An end-to-end data analysis project on the **Netflix Titles** dataset (8,807 Movies & TV Shows). The project covers data cleaning, exploratory data analysis, statistical distributions, correlation analysis, and a fully interactive HTML dashboard — all powered by Python and rendered with ECharts / Plotly.

---

## 📊 Live Dashboard Preview

Open `netflix_dashboard.html` directly in any modern browser — no server required. The dashboard is fully self-contained and loads data from the generated JSON files.

---

## 📁 Project Structure

```
netflix-analysis/
│
├── netflix_titles.csv          # Source dataset (Kaggle)
│
├── data_cleaning.py            # Step 1 — Audit & clean the raw dataset
├── analyze_netflix.py          # Step 2 — Core EDA: KPIs, trends, genres, directors
├── compute_distributions.py    # Step 3 — Column-by-column statistical distributions
├── compute_correlations.py     # Step 4 — Cross-variable correlation analysis
├── export_rows.py              # Step 5 — Export all rows to JSON for the dashboard
│
├── cleaning_report.json        # Output of data_cleaning.py
├── netflix_analysis.json       # Output of analyze_netflix.py
├── distribution_data.json      # Output of compute_distributions.py
├── correlation_data.json       # Output of compute_correlations.py
├── netflix_rows.json           # Output of export_rows.py
│
├── netflix_dashboard.html      # 📺 Interactive dashboard (open in browser)
└── gen_inline.py               # Utility — inlines JSON data into the HTML
```

---

## 🚀 Getting Started

### Prerequisites

```bash
pip install pandas numpy scipy
```

### Run the pipeline (in order)

```bash
python data_cleaning.py
python analyze_netflix.py
python compute_distributions.py
python compute_correlations.py
python export_rows.py
```

Then open **`netflix_dashboard.html`** in your browser.

---

## 🧹 Data Cleaning (`data_cleaning.py`)

Audits all 8,807 rows across 12 columns and applies five cleaning steps:

| Step | Action | Records Fixed |
|------|--------|--------------|
| C1 | Strip leading/trailing whitespace from all string columns | 1 cell |
| C2 | Move duration values mis-entered in the `rating` column | 3 rows |
| C3 | Standardise `"UR"` (Unrated) → `"NR"` (Not Rated) | 3 rows |
| C4 | Fill nulls: `director`/`cast`/`country` → `"Unknown"`, `rating` → `"Not Rated"` | 4,294 nulls |
| C5 | Reformat `date_added` from free-text to ISO 8601 (`YYYY-MM-DD`) | 8,797 dates |

Outputs a full audit report to `cleaning_report.json`.

---

## 📈 Analysis Modules

### `analyze_netflix.py` — Core EDA

Computes 15 analyses and saves results to `netflix_analysis.json`:

- **Summary KPIs** — total titles, movies vs TV shows, year range, countries
- **Missing value audit** — per-column counts and percentages
- **Top 10 countries** by content production
- **Content added per year** — Movies vs TV Shows trend (2008–2021)
- **Rating distribution** — top 10 maturity ratings
- **Top 10 genres** — extracted from multi-value `listed_in` column
- **Movie duration distribution** — bucketed (< 30 min → > 180 min)
- **TV Show seasons distribution** — 1 through 10+ seasons
- **Release year distribution** — from year 2000 onwards
- **Top 10 directors** by title count
- **Monthly additions** — which months Netflix adds the most content
- **Descriptive stats** for movie duration (mean, median, std, min, max)

### `compute_distributions.py` — Statistical Distributions

Analyses every column individually, saving to `distribution_data.json`:

- **Numerical** (`release_year`, `movie duration`, `TV seasons`, `year_added`): histogram + box-plot stats (Q1, Q3, IQR, outlier count)
- **Categorical** (`type`, `rating`, `country`, `genre`, `director`, `month_added`): frequency distributions, top-15 rankings

### `compute_correlations.py` — Correlation Analysis

Computes 9 cross-variable views, saving to `correlation_data.json`:

| # | Variables | Chart Type |
|---|-----------|-----------|
| 1 | Type vs Rating | Heatmap |
| 2 | Type vs Year Added | Dual-line chart |
| 3 | Release Year vs Duration | Scatter (decade avg + Pearson r) |
| 4 | Rating vs Duration | Box plot per rating |
| 5 | Country vs Type | Stacked bar (top 10 countries) |
| 6 | Rating vs Type | Grouped bar |
| 7 | Release Year vs Year Added | Median gap trend |
| 8 | Genre vs Type | Horizontal stacked bar |
| 9 | Numerical correlation matrix | Heatmap (Pearson r) |

### `export_rows.py` — Row Export

Exports all 8,807 rows as a flat JSON array (`netflix_rows.json`) for the dashboard's data table.

---

## 🖥️ Dashboard (`netflix_dashboard.html`)

A dark-themed, three-panel analytics dashboard with 14 navigable chapters:

| Chapter | Content |
|---------|---------|
| About Data | Dataset schema, column types, raw data table |
| Data Cleaning | Before/after view of all 5 cleaning steps |
| Overview | High-level KPI cards |
| KPI Dashboard | 16 KPIs at a glance |
| Distribution | Histograms & box plots for every column |
| Correlation | 9 cross-variable charts |
| Content Type | Movie vs TV Show breakdown |
| Geography | Top countries by production |
| Genres | Top genre analysis |
| Ratings | Maturity rating breakdown |
| Time Trends | Yearly & monthly addition trends |
| Duration | Movie runtime & TV seasons analysis |
| Directors | Top directors by title count |
| Data Quality | Missing value audit |
| Key Insights | Top 5 ranked analytical findings |
| AI Analysis | Groq-powered AI Q&A about the dataset |

**Tech stack:** Python · pandas · numpy · scipy · ECharts 5 · Plotly.js

---

## 📦 Dataset

- **Source:** [Netflix Movies and TV Shows — Kaggle](https://www.kaggle.com/datasets/shivamb/netflix-shows)
- **File:** `netflix_titles.csv`
- **Rows:** 8,807 titles
- **Columns:** 12 (`show_id`, `type`, `title`, `director`, `cast`, `country`, `date_added`, `release_year`, `rating`, `duration`, `listed_in`, `description`)
- **Coverage:** Content available on Netflix as of mid-2021; release years 1925–2021; 123 countries

---

## 📄 License

This project is for educational and portfolio purposes. The dataset is sourced from Kaggle under its original license.
