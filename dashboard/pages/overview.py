import streamlit as st

from utils.figures import build_kpis, monthly_revenue_trend
from utils.ui import insight_block, page_header, render_metric_card, section_intro


def render(datasets, notebook_content):
    page_header(
        "Overview",
        "Executive summary of revenue scale, customer activity, and order performance using the processed notebook outputs.",
    )

    master_df = datasets["master_df"].copy()
    min_date = master_df["order_purchase_timestamp"].min().date()
    max_date = master_df["order_purchase_timestamp"].max().date()

    st.sidebar.markdown("### Overview Filters")
    selected_dates = st.sidebar.date_input(
        "Purchase date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        key="overview_date_range",
    )

    if isinstance(selected_dates, tuple) and len(selected_dates) == 2:
        start_date, end_date = selected_dates
        filtered = master_df[
            master_df["order_purchase_timestamp"].dt.date.between(start_date, end_date)
        ].copy()
    else:
        filtered = master_df

    kpis = build_kpis(filtered)
    cols = st.columns(4)
    with cols[0]:
        render_metric_card("Total Revenue", f"R${kpis['total_revenue']:,.0f}")
    with cols[1]:
        render_metric_card("Total Orders", f"{kpis['total_orders']:,}")
    with cols[2]:
        render_metric_card("Total Customers", f"{kpis['total_customers']:,}")
    with cols[3]:
        render_metric_card("Average Order Value", f"R${kpis['average_order_value']:,.2f}")

    section_intro(
        "Monthly Revenue Trend",
        "Notebook trend logic reused directly to show how revenue changes across the selected time window.",
    )
    monthly_revenue = datasets["monthly_revenue"].copy()
    if isinstance(selected_dates, tuple) and len(selected_dates) == 2:
        monthly_revenue = monthly_revenue[
            monthly_revenue["month"].dt.date.between(start_date, end_date)
        ].copy()
    st.plotly_chart(monthly_revenue_trend(monthly_revenue), use_container_width=True)
    insight_block(notebook_content["overview.monthly_revenue"])
