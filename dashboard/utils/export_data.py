import json
from pathlib import Path

import pandas as pd
from scipy.stats import chi2_contingency, f_oneway


DASHBOARD_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = DASHBOARD_DIR.parent
DATA_DIR = DASHBOARD_DIR / "data"
NOTEBOOK_PATH = REPO_ROOT / "notebook3ae3de3e61.ipynb"


RAW_FILES = {
    "customers": "olist_customers_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "products": "olist_products_dataset.csv",
    "translation": "product_category_name_translation.csv",
}


NOTEBOOK_CONTENT_MAP = {
    "overview.monthly_revenue": 45,
    "revenue.revenue_by_state": 59,
    "revenue.top_categories": 64,
    "revenue.pareto": 64,
    "revenue.customer_concentration": 71,
    "customer.rfm_intro": 77,
    "customer.rfm": 79,
    "customer.segment_distribution": 83,
    "customer.segment_revenue": 87,
    "customer.clv_distribution": 92,
    "customer.top_clv": 96,
    "customer.cohort_heatmap": 102,
    "customer.retention_curve": 105,
    "geographic.choropleth": 110,
    "product.treemap": 121,
    "delivery.review_relationship": 126,
    "payment.distribution": 131,
    "payment.aov": 135,
    "stats.anova": 140,
    "stats.chi_square": 144,
    "about.key_findings": 146,
    "about.recommendations": 147,
    "about.limitations": 148,
    "about.future_work": 149,
}


STATE_NAMES = {
    "AC": "Acre",
    "AL": "Alagoas",
    "AP": "Amapa",
    "AM": "Amazonas",
    "BA": "Bahia",
    "CE": "Ceara",
    "DF": "Distrito Federal",
    "ES": "Espirito Santo",
    "GO": "Goias",
    "MA": "Maranhao",
    "MT": "Mato Grosso",
    "MS": "Mato Grosso do Sul",
    "MG": "Minas Gerais",
    "PA": "Para",
    "PB": "Paraiba",
    "PR": "Parana",
    "PE": "Pernambuco",
    "PI": "Piaui",
    "RJ": "Rio de Janeiro",
    "RN": "Rio Grande do Norte",
    "RS": "Rio Grande do Sul",
    "RO": "Rondonia",
    "RR": "Roraima",
    "SC": "Santa Catarina",
    "SP": "Sao Paulo",
    "SE": "Sergipe",
    "TO": "Tocantins",
}


def load_raw_datasets():
    datasets = {}
    for name, filename in RAW_FILES.items():
        path = DATA_DIR / filename
        if not path.exists():
            raise FileNotFoundError(f"Missing raw dataset: {path}")
        datasets[name] = pd.read_csv(path)
    return datasets


def patch_translation_lookup(datasets):
    new_categories = pd.DataFrame(
        {
            "product_category_name": [
                "pc_gamer",
                "portateis_cozinha_e_preparadores_de_alimentos",
            ],
            "product_category_name_english": [
                "gamer_pc",
                "portable_kitchen_and_food_preparation_appliances",
            ],
        }
    )

    datasets["translation"] = pd.concat(
        [datasets["translation"], new_categories],
        ignore_index=True,
    )
    return datasets


def create_datetime_features(datasets):
    orders = datasets["orders"].copy()
    reviews = datasets["reviews"].copy()
    order_items = datasets["order_items"].copy()

    order_date_cols = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]

    for col in order_date_cols:
        orders[col] = pd.to_datetime(orders[col])

    review_date_cols = [
        "review_creation_date",
        "review_answer_timestamp",
    ]

    for col in review_date_cols:
        reviews[col] = pd.to_datetime(reviews[col])

    order_items["shipping_limit_date"] = pd.to_datetime(
        order_items["shipping_limit_date"]
    )

    orders["purchase_year"] = orders["order_purchase_timestamp"].dt.year
    orders["purchase_quarter"] = orders["order_purchase_timestamp"].dt.quarter
    orders["purchase_month"] = orders["order_purchase_timestamp"].dt.month
    orders["purchase_month_name"] = orders["order_purchase_timestamp"].dt.month_name()
    orders["purchase_weekday"] = orders["order_purchase_timestamp"].dt.dayofweek
    orders["purchase_weekday_name"] = orders["order_purchase_timestamp"].dt.day_name()
    orders["purchase_day"] = orders["order_purchase_timestamp"].dt.day
    orders["purchase_hour"] = orders["order_purchase_timestamp"].dt.hour

    orders["approval_delay_days"] = (
        (orders["order_approved_at"] - orders["order_purchase_timestamp"]).dt.total_seconds()
        / 86400
    ).round(2)

    orders["delivery_days"] = (
        (
            orders["order_delivered_customer_date"]
            - orders["order_purchase_timestamp"]
        ).dt.total_seconds()
        / 86400
    ).round(2)

    orders["estimated_delivery_days"] = (
        (
            orders["order_estimated_delivery_date"]
            - orders["order_purchase_timestamp"]
        ).dt.total_seconds()
        / 86400
    ).round(2)

    orders["late_delivery_days"] = (
        (
            orders["order_delivered_customer_date"]
            - orders["order_estimated_delivery_date"]
        ).dt.total_seconds()
        / 86400
    ).round(2)

    datasets["orders"] = orders
    datasets["reviews"] = reviews
    datasets["order_items"] = order_items

    return datasets


def create_financial_features(datasets):
    order_items = datasets["order_items"].copy()
    payments = datasets["payments"].copy()

    item_features = (
        order_items.groupby("order_id", as_index=False)
        .agg(
            product_value=("price", "sum"),
            shipping_cost=("freight_value", "sum"),
            item_count=("order_item_id", "count"),
            distinct_products=("product_id", "nunique"),
            avg_item_price=("price", "mean"),
        )
    )

    payment_features = (
        payments.groupby("order_id", as_index=False)
        .agg(
            actual_revenue=("payment_value", "sum"),
            payment_installments=("payment_installments", "max"),
        )
    )

    financial_features = item_features.merge(
        payment_features,
        on="order_id",
        how="outer",
    )

    financial_features["total_order_value"] = (
        financial_features["product_value"] + financial_features["shipping_cost"]
    )

    financial_features["avg_shipping_per_item"] = (
        financial_features["shipping_cost"] / financial_features["item_count"]
    ).round(2)

    financial_features["shipping_pct"] = (
        financial_features["shipping_cost"] / financial_features["total_order_value"] * 100
    ).round(2)

    financial_features["avg_order_item_value"] = (
        financial_features["total_order_value"] / financial_features["item_count"]
    ).round(2)

    datasets["financial_features"] = financial_features
    return datasets


def build_master_dataset(datasets):
    customers = datasets["customers"]
    orders = datasets["orders"]
    reviews = datasets["reviews"]
    financial_features = datasets["financial_features"]

    review_features = reviews.groupby("order_id", as_index=False).agg(
        review_score=("review_score", "first")
    )

    master_df = orders.copy()
    master_df = master_df.merge(customers, on="customer_id", how="left")
    master_df = master_df.merge(financial_features, on="order_id", how="left")
    master_df = master_df.merge(review_features, on="order_id", how="left")

    datasets["review_features"] = review_features
    datasets["master_df"] = master_df
    return datasets


def build_aggregates(datasets):
    master_df = datasets["master_df"]
    order_items = datasets["order_items"]
    products = datasets["products"]
    translation = datasets["translation"]
    payments = datasets["payments"]
    review_features = datasets["review_features"]

    monthly_revenue = (
        master_df.set_index("order_purchase_timestamp")["actual_revenue"]
        .resample("ME")
        .sum()
        .reset_index()
        .rename(
            columns={
                "order_purchase_timestamp": "month",
                "actual_revenue": "revenue",
            }
        )
    )
    monthly_revenue = monthly_revenue.iloc[:-2]

    monthly_orders = (
        master_df.set_index("order_purchase_timestamp")["order_id"]
        .resample("ME")
        .count()
        .reset_index()
        .rename(
            columns={
                "order_purchase_timestamp": "month",
                "order_id": "orders",
            }
        )
    )
    monthly_orders = monthly_orders.iloc[:-2]

    state_revenue = (
        master_df.groupby("customer_state", as_index=False)
        .agg(
            Revenue=("actual_revenue", "sum"),
            Orders=("order_id", "nunique"),
        )
    )
    state_revenue["AOV"] = state_revenue["Revenue"] / state_revenue["Orders"]
    state_revenue["State"] = state_revenue["customer_state"].map(STATE_NAMES)

    category_revenue = (
        order_items.merge(
            products[["product_id", "product_category_name"]],
            on="product_id",
            how="left",
        )
        .merge(
            translation,
            on="product_category_name",
            how="left",
        )
        .groupby("product_category_name_english", as_index=False)["price"]
        .sum()
        .sort_values("price", ascending=False)
    )

    pareto_df = category_revenue.copy()
    pareto_df["cum_revenue"] = pareto_df["price"].cumsum()
    pareto_df["cum_pct"] = pareto_df["cum_revenue"] / pareto_df["price"].sum() * 100

    customer_revenue = (
        master_df.groupby("customer_unique_id", as_index=False)["actual_revenue"]
        .sum()
        .sort_values("actual_revenue", ascending=False)
    )
    customer_revenue["cum_revenue"] = customer_revenue["actual_revenue"].cumsum()
    customer_revenue["cum_pct"] = (
        customer_revenue["cum_revenue"] / customer_revenue["actual_revenue"].sum() * 100
    )

    snapshot_date = master_df["order_purchase_timestamp"].max() + pd.Timedelta(days=1)
    rfm = (
        master_df.groupby("customer_unique_id")
        .agg(
            Recency=(
                "order_purchase_timestamp",
                lambda x: (snapshot_date - x.max()).days,
            ),
            Frequency=("order_id", "nunique"),
            Monetary=("actual_revenue", "sum"),
        )
        .reset_index()
    )

    rfm["R_Score"] = pd.qcut(rfm["Recency"], 4, labels=[4, 3, 2, 1])
    rfm["F_Score"] = pd.qcut(
        rfm["Frequency"].rank(method="first"),
        4,
        labels=[1, 2, 3, 4],
    )
    rfm["M_Score"] = pd.qcut(rfm["Monetary"], 4, labels=[1, 2, 3, 4])
    rfm["RFM_Score"] = (
        rfm["R_Score"].astype(str)
        + rfm["F_Score"].astype(str)
        + rfm["M_Score"].astype(str)
    )

    rfm["Segment"] = "Others"
    rfm.loc[(rfm["R_Score"] >= 3) & (rfm["M_Score"] >= 3), "Segment"] = "Champions"
    rfm.loc[
        (rfm["R_Score"] >= 3) & (rfm["M_Score"] <= 2),
        "Segment",
    ] = "Potential Loyalists"
    rfm.loc[(rfm["R_Score"] <= 2) & (rfm["M_Score"] >= 3), "Segment"] = "At Risk"
    rfm.loc[
        (rfm["R_Score"] <= 2) & (rfm["M_Score"] <= 2),
        "Segment",
    ] = "Lost Customers"

    segment_counts = rfm["Segment"].value_counts().reset_index()
    segment_counts.columns = ["Segment", "Customers"]

    segment_revenue = (
        rfm.groupby("Segment", as_index=False)
        .agg(Revenue=("Monetary", "sum"))
        .sort_values("Revenue", ascending=False)
    )
    segment_revenue["Revenue Share"] = (
        segment_revenue["Revenue"] / segment_revenue["Revenue"].sum() * 100
    ).round(2)

    clv = rfm.copy().rename(columns={"Monetary": "CLV"})
    top_clv = clv.nlargest(20, "CLV").copy()
    top_clv["Customer"] = [f"Customer {i}" for i in range(1, len(top_clv) + 1)]

    cohort = master_df[["customer_unique_id", "order_purchase_timestamp"]].copy()
    cohort["OrderMonth"] = cohort["order_purchase_timestamp"].dt.to_period("M")
    cohort["CohortMonth"] = cohort.groupby("customer_unique_id")["OrderMonth"].transform("min")
    cohort["CohortIndex"] = (
        (cohort["OrderMonth"].dt.year - cohort["CohortMonth"].dt.year) * 12
        + (cohort["OrderMonth"].dt.month - cohort["CohortMonth"].dt.month)
    )

    cohort_counts = (
        cohort.groupby(["CohortMonth", "CohortIndex"])["customer_unique_id"]
        .nunique()
        .reset_index()
    )
    cohort_matrix = cohort_counts.pivot(
        index="CohortMonth",
        columns="CohortIndex",
        values="customer_unique_id",
    )
    retention = cohort_matrix.div(cohort_matrix[0], axis=0) * 100
    retention.index = retention.index.astype(str)

    retention_curve = retention.drop(columns=0).agg(["mean", "count"]).T.reset_index()
    retention_curve.columns = ["Months", "Retention", "Cohorts"]
    retention_curve = retention_curve[retention_curve["Cohorts"] >= 5]

    delivery_state = (
        master_df.groupby("customer_state", as_index=False)
        .agg(
            Avg_Delivery_Time=("delivery_days", "mean"),
            Orders=("order_id", "nunique"),
        )
        .sort_values("Avg_Delivery_Time", ascending=False)
    )

    products_enriched = products.merge(translation, on="product_category_name", how="left")
    product_df = (
        order_items.merge(
            products_enriched[["product_id", "product_category_name_english"]],
            on="product_id",
            how="left",
        )
        .merge(
            review_features,
            on="order_id",
            how="left",
        )
    )

    category_summary = (
        product_df.groupby("product_category_name_english", as_index=False)
        .agg(
            Revenue=("price", "sum"),
            Orders=("order_id", "nunique"),
            Avg_Review=("review_score", "mean"),
        )
    )
    category_summary["Category"] = (
        category_summary["product_category_name_english"]
        .fillna("Unknown")
        .str.replace("_", " ")
        .str.title()
    )

    delivery_review = (
        master_df.groupby("review_score", as_index=False)
        .agg(
            Avg_Delivery=("delivery_days", "mean"),
            Orders=("order_id", "count"),
        )
    )
    delivery_review["Avg_Delivery"] = delivery_review["Avg_Delivery"].round(1)

    payment_summary = (
        payments.groupby("payment_type", as_index=False)
        .agg(Orders=("order_id", "count"))
        .sort_values("Orders", ascending=False)
    )
    payment_summary["Payment Method"] = (
        payment_summary["payment_type"].str.replace("_", " ").str.title()
    )
    payment_summary = payment_summary[payment_summary["Payment Method"] != "Not Defined"]

    payment_value = payments.merge(
        datasets["financial_features"][["order_id", "actual_revenue"]],
        on="order_id",
        how="left",
    )
    payment_value = (
        payment_value.groupby("payment_type", as_index=False)
        .agg(
            Avg_Order_Value=("actual_revenue", "mean"),
            Orders=("order_id", "count"),
        )
    )
    payment_value["Payment Method"] = (
        payment_value["payment_type"].str.replace("_", " ").str.title()
    )
    payment_value = payment_value[payment_value["Payment Method"] != "Not Defined"]
    payment_value["Avg_Order_Value"] = payment_value["Avg_Order_Value"].round(2)
    payment_value = payment_value.sort_values("Avg_Order_Value", ascending=False)

    anova_groups = [
        master_df.loc[master_df["review_score"] == score, "delivery_days"].dropna()
        for score in sorted(master_df["review_score"].dropna().unique())
    ]
    f_stat, p_value = f_oneway(*anova_groups)
    anova_results = pd.DataFrame(
        [
            {
                "f_statistic": round(f_stat, 2),
                "p_value": p_value,
                "alpha": 0.05,
                "decision": (
                    "Reject the null hypothesis."
                    if p_value < 0.05
                    else "Fail to reject the null hypothesis."
                ),
                "interpretation": (
                    "Average delivery time differs significantly across review scores."
                    if p_value < 0.05
                    else "Average delivery time does not differ significantly across review scores."
                ),
            }
        ]
    )

    chi_table = pd.crosstab(payments["payment_type"], review_features["review_score"])
    chi2, p, dof, expected = chi2_contingency(chi_table)
    chi_square_results = pd.DataFrame(
        [
            {
                "chi_square_statistic": round(chi2, 2),
                "p_value": p,
                "degrees_of_freedom": dof,
                "alpha": 0.05,
                "decision": (
                    "Reject the null hypothesis."
                    if p < 0.05
                    else "Fail to reject the null hypothesis."
                ),
                "interpretation": (
                    "Payment method and review score are associated."
                    if p < 0.05
                    else "No statistically significant association found."
                ),
            }
        ]
    )

    return {
        "master_df": master_df,
        "monthly_revenue": monthly_revenue,
        "monthly_orders": monthly_orders,
        "state_revenue": state_revenue,
        "category_revenue": category_revenue,
        "pareto_df": pareto_df,
        "customer_revenue": customer_revenue,
        "rfm": rfm,
        "segment_counts": segment_counts,
        "segment_revenue": segment_revenue,
        "clv": clv,
        "top_clv": top_clv,
        "retention": retention.reset_index().rename(columns={"index": "CohortMonth"}),
        "retention_curve": retention_curve,
        "delivery_state": delivery_state,
        "category_summary": category_summary,
        "delivery_review": delivery_review,
        "payment_summary": payment_summary,
        "payment_value": payment_value,
        "anova_results": anova_results,
        "chi_square_results": chi_square_results,
    }


def export_notebook_content():
    notebook = json.loads(NOTEBOOK_PATH.read_text(encoding="utf-8"))
    content = {}
    for key, cell_index in NOTEBOOK_CONTENT_MAP.items():
        content[key] = "".join(notebook["cells"][cell_index].get("source", [])).strip()
    content["meta"] = {
        "source_notebook": NOTEBOOK_PATH.name,
    }
    output_path = DATA_DIR / "notebook_content.json"
    output_path.write_text(json.dumps(content, indent=2), encoding="utf-8")


def export_datasets(datasets):
    date_columns = {
        "master_df": [
            "order_purchase_timestamp",
            "order_approved_at",
            "order_delivered_carrier_date",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
        ],
        "monthly_revenue": ["month"],
        "monthly_orders": ["month"],
    }

    for name, df in datasets.items():
        output_path = DATA_DIR / f"{name}.csv"
        frame = df.copy()
        for column in date_columns.get(name, []):
            if column in frame.columns:
                frame[column] = pd.to_datetime(frame[column]).dt.strftime("%Y-%m-%d %H:%M:%S")
        frame.to_csv(output_path, index=False)

    manifest = {
        "generated_files": sorted([f"{name}.csv" for name in datasets]),
        "source_notebook": NOTEBOOK_PATH.name,
    }
    (DATA_DIR / "export_manifest.json").write_text(
        json.dumps(manifest, indent=2),
        encoding="utf-8",
    )


def main():
    datasets = load_raw_datasets()
    datasets = patch_translation_lookup(datasets)
    datasets = create_datetime_features(datasets)
    datasets = create_financial_features(datasets)
    datasets = build_master_dataset(datasets)
    aggregates = build_aggregates(datasets)
    export_datasets(aggregates)
    export_notebook_content()
    print("Processed dashboard datasets exported successfully.")


if __name__ == "__main__":
    main()
