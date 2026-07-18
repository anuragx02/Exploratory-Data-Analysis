# Brazilian E-Commerce Analytics Dashboard

An end-to-end analytics project built on the Olist Brazilian e-commerce dataset and presented as an interactive Streamlit dashboard.

This project started as a Jupyter Notebook analysis and was then migrated into a recruiter-friendly business intelligence dashboard while preserving the notebook as the analytical source of truth.

## Dataset Source

**Official Kaggle Dataset:** [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

If you are reviewing this project, you can inspect the original dataset directly on Kaggle and compare it with the dashboard insights presented here.

## Why This Project Matters

This project demonstrates the ability to:

- work with real-world multi-table transactional data
- clean and transform messy datasets into analysis-ready outputs
- perform business-focused exploratory data analysis
- build interactive dashboards for non-technical stakeholders
- separate ETL logic from presentation for better maintainability and performance

## What The Dashboard Covers

The dashboard provides interactive views across:

- Revenue Analytics
- Customer Analytics
- Geographic Analytics
- Product Analytics
- Delivery Analytics
- Payment Analytics
- Statistical Analysis

Key business analyses include:

- KPI tracking for revenue, orders, customers, and average order value
- monthly revenue trends
- Pareto analysis of category revenue
- customer revenue concentration
- RFM segmentation
- customer lifetime value analysis
- cohort retention analysis
- Brazil state-level revenue mapping
- delivery performance analysis
- payment behavior analysis
- ANOVA and Chi-Square statistical tests

## Business Value

The dashboard helps answer questions such as:

- Which product categories drive most of the revenue?
- How concentrated is revenue across customers and regions?
- Which customer segments are most valuable and most at risk?
- How does delivery speed influence customer satisfaction?
- Which payment methods contribute the highest transaction value?

## Tech Stack

- Python
- Streamlit
- Pandas
- NumPy
- Plotly Express
- Plotly Graph Objects
- SciPy

## Project Architecture

This project is intentionally split into two layers:

### 1. Notebook / ETL Layer

The notebook remains the source of truth for:

- data cleaning
- feature engineering
- analytical calculations
- business logic
- statistical logic

To avoid recomputing everything every time the dashboard starts, the notebook logic was extracted into an export pipeline that generates processed datasets.

### 2. Dashboard / Presentation Layer

The Streamlit app loads those processed datasets and focuses only on:

- navigation
- filtering
- visual storytelling
- interactive charts
- stakeholder-friendly business insights

## Repository Structure

```text
.
├── notebook3ae3de3e61.ipynb
├── README.md
├── dashboard/
│   ├── app.py
│   ├── requirements.txt
│   ├── assets/
│   ├── data/
│   ├── pages/
│   └── utils/
└── requirements.txt
```

### Important Files

- `notebook3ae3de3e61.ipynb`
  - Original analysis notebook and analytical source of truth

- `dashboard/utils/export_data.py`
  - Recreates notebook preprocessing and exports processed dashboard datasets

- `dashboard/utils/loaders.py`
  - Loads processed files into the Streamlit app with caching

- `dashboard/utils/figures.py`
  - Contains reusable Plotly figure builders

- `dashboard/utils/ui.py`
  - Handles app styling and reusable UI helpers

- `dashboard/app.py`
  - Main Streamlit entry point and sidebar navigation

- `dashboard/pages/`
  - Modular page-level dashboard sections

## Data Flow

The application works in this sequence:

1. Raw Olist CSV files are stored in `dashboard/data/`
2. `dashboard/utils/export_data.py` processes them using notebook-aligned logic
3. Processed datasets such as `master_df.csv`, `rfm.csv`, and `monthly_revenue.csv` are generated
4. The Streamlit app loads those processed files
5. Plotly charts and business insights are rendered in an interactive dashboard

This separation keeps the dashboard fast and maintainable.

## Processed Outputs

Examples of generated analytical files include:

- `master_df.csv`
- `monthly_revenue.csv`
- `state_revenue.csv`
- `rfm.csv`
- `retention.csv`
- `category_summary.csv`
- `payment_summary.csv`
- `payment_value.csv`
- `anova_results.csv`
- `chi_square_results.csv`
- `notebook_content.json`

## How To Run The Project

### 1. Install dependencies

```bash
pip install -r dashboard/requirements.txt
```

### 2. Generate processed dashboard files

If only the original raw CSV files are present, run:

```bash
python -m dashboard.utils.export_data
```

### 3. Launch the Streamlit app

```bash
streamlit run dashboard/app.py
```

## Notes For Recruiters

This project is a strong fit for roles involving:

- Data Analytics
- Business Intelligence
- Product Analytics
- Data Visualization
- Python-based dashboard development

It highlights both analytical thinking and application engineering:

- structured data modeling from multiple source tables
- stakeholder-focused reporting
- interactive BI dashboard development
- modular Python project organization

## What I Learned

Through this project, I strengthened my understanding of:

- converting notebook-based analysis into production-style application structure
- balancing analytical accuracy with dashboard usability
- building reusable data and visualization layers
- communicating business insights through interactive storytelling

## Future Improvements

Possible next steps include:

- automated refresh of processed datasets
- model-based churn prediction
- predictive CLV forecasting
- demand forecasting
- deployment with cloud hosting
- cleaner dataset management for large source files

## Dataset

This project uses the Olist Brazilian e-commerce dataset and related supporting files stored locally in `dashboard/data/`.

Direct dataset link: [https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

## Contact

If you are a recruiter, hiring manager, or collaborator and would like a walkthrough of the project, feel free to connect through my GitHub profile or portfolio links attached in my resume.
