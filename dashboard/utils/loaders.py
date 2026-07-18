import json

import pandas as pd
import streamlit as st

from utils.paths import ASSETS_DIR, DATA_DIR


DATASET_CONFIG = {
    "master_df": {
        "path": DATA_DIR / "master_df.csv",
        "parse_dates": [
            "order_purchase_timestamp",
            "order_approved_at",
            "order_delivered_carrier_date",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
        ],
    },
    "monthly_revenue": {
        "path": DATA_DIR / "monthly_revenue.csv",
        "parse_dates": ["month"],
    },
    "monthly_orders": {
        "path": DATA_DIR / "monthly_orders.csv",
        "parse_dates": ["month"],
    },
    "state_revenue": {"path": DATA_DIR / "state_revenue.csv"},
    "category_revenue": {"path": DATA_DIR / "category_revenue.csv"},
    "pareto_df": {"path": DATA_DIR / "pareto_df.csv"},
    "customer_revenue": {"path": DATA_DIR / "customer_revenue.csv"},
    "rfm": {"path": DATA_DIR / "rfm.csv"},
    "segment_counts": {"path": DATA_DIR / "segment_counts.csv"},
    "segment_revenue": {"path": DATA_DIR / "segment_revenue.csv"},
    "clv": {"path": DATA_DIR / "clv.csv"},
    "top_clv": {"path": DATA_DIR / "top_clv.csv"},
    "retention": {"path": DATA_DIR / "retention.csv"},
    "retention_curve": {"path": DATA_DIR / "retention_curve.csv"},
    "delivery_state": {"path": DATA_DIR / "delivery_state.csv"},
    "category_summary": {"path": DATA_DIR / "category_summary.csv"},
    "delivery_review": {"path": DATA_DIR / "delivery_review.csv"},
    "payment_summary": {"path": DATA_DIR / "payment_summary.csv"},
    "payment_value": {"path": DATA_DIR / "payment_value.csv"},
    "anova_results": {"path": DATA_DIR / "anova_results.csv"},
    "chi_square_results": {"path": DATA_DIR / "chi_square_results.csv"},
}


def _read_csv(path, parse_dates=None):
    if not path.exists():
        raise FileNotFoundError(
            f"Missing processed dataset: {path.name}. Run `python -m dashboard.utils.export_data` first."
        )
    return pd.read_csv(path, parse_dates=parse_dates or [])


@st.cache_data(show_spinner=False)
def load_processed_datasets():
    datasets = {}
    for name, config in DATASET_CONFIG.items():
        datasets[name] = _read_csv(config["path"], config.get("parse_dates"))

    retention = datasets["retention"].copy()
    retention = retention.rename(columns={retention.columns[0]: "CohortMonth"})
    retention = retention.set_index("CohortMonth")
    retention.columns = [int(float(column)) for column in retention.columns]
    datasets["retention"] = retention

    for score_column in ["R_Score", "F_Score", "M_Score"]:
        if score_column in datasets["rfm"].columns:
            datasets["rfm"][score_column] = datasets["rfm"][score_column].astype(str)

    return datasets


@st.cache_data(show_spinner=False)
def load_notebook_content():
    path = DATA_DIR / "notebook_content.json"
    if not path.exists():
        raise FileNotFoundError(
            "Missing notebook_content.json. Run `python -m dashboard.utils.export_data` first."
        )
    return json.loads(path.read_text(encoding="utf-8"))


@st.cache_data(show_spinner=False)
def load_brazil_geojson():
    path = ASSETS_DIR / "brazil-states.geojson"
    if not path.exists():
        raise FileNotFoundError("Missing dashboard/assets/brazil-states.geojson.")
    return json.loads(path.read_text(encoding="utf-8"))

