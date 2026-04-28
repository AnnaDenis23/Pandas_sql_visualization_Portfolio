# Pandas / SQL / Data Visualization Portfolio

Practical skills in data analysis using **Pandas**, **SQL**, **Matplotlib**, **Seaborn** and **Plotly**.

---

## Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/AnnaDenis23/pandas-sql-visualization-portfolio.git
cd pandas-sql-visualization-portfolio
```

### 2. Run setup script

```bash
python setup.py
```

That's it. The script will automatically:
- create a virtual environment
- install all dependencies
- verify the installation
- open Jupyter Notebook in your browser

> **Requires Python 3.8+** — check with `python --version`

---

## Manual Setup (if needed)

```bash
python -m venv .venv

# macOS / Linux / WSL:
source .venv/bin/activate

# Windows:
.venv\Scripts\activate

pip install -r requirements.txt
jupyter notebook notebooks/
```

---

## Project Structure

```
pandas-sql-visualization-portfolio/
│
├── data/                    # Datasets (CSV, SQLite)
├── notebooks/
│   ├── sql/                 # SQL analysis notebooks
│   └── vizualization/       # Visualization notebooks
├── scripts/
│   └── check_environment.py
│
├── setup.py                 # ← run this to get started
├── requirements.txt
└── README.md
```

---

## Notebooks

| Notebook | Topic |
|---|---|
| `sql_ab_test_analysis.ipynb` | A/B experiment evaluation |
| `sql_joins_data_merging.ipynb` | Combining datasets |
| `sql_aggregations_metrics.ipynb` | Business metrics |
| `sql_subqueries_analysis.ipynb` | Subqueries |
| `viz_line_trends_analysis.ipynb` | Time series analysis |
| `viz_hist_distribution_analysis.ipynb` | Distribution insights |
| `viz_plotly_interactive_dashboard.ipynb` | Interactive dashboard |
| `viz_seaborn_advanced_plots.ipynb` | Advanced plots |
| `viz_scatter_correlation_analysis.ipynb` | Correlation analysis |
| `viz_heatmap_correlation_matrix.ipynb` | Heatmap |

---

## Technologies

Python · Pandas · NumPy · Matplotlib · Seaborn · Plotly · SQLite · Jupyter Notebook
