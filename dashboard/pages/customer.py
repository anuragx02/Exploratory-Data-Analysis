import streamlit as st

from utils.figures import (
    retention_curve_chart,
    retention_heatmap,
    rfm_segmentation,
    segment_distribution,
    top_customers_by_clv,
)
from utils.ui import insight_block, page_header, section_intro


def render(datasets, notebook_content):
    page_header(
        "Customer Analytics",
        "Customer segmentation, lifetime value, and retention views directly based on the notebook's RFM and cohort workflow.",
    )

    st.sidebar.markdown("### Customer Filters")
    segment_options = sorted(datasets["rfm"]["Segment"].dropna().unique().tolist())
    selected_segments = st.sidebar.multiselect(
        "Customer segments",
        options=segment_options,
        default=segment_options,
        key="customer_segments",
    )

    if not selected_segments:
        st.info("Select at least one customer segment to display the customer analytics views.")
        return

    filtered_rfm = datasets["rfm"][datasets["rfm"]["Segment"].isin(selected_segments)].copy()
    sample_rfm = filtered_rfm.sample(min(15000, len(filtered_rfm)), random_state=42)
    segment_counts = (
        filtered_rfm["Segment"].value_counts().reindex(selected_segments).dropna().reset_index()
    )
    segment_counts.columns = ["Segment", "Customers"]

    section_intro(
        "RFM Segmentation",
        "Customers are grouped into behavioral segments using the notebook's Recency, Frequency, and Monetary scores.",
    )
    st.markdown(notebook_content["customer.rfm_intro"])
    st.plotly_chart(rfm_segmentation(sample_rfm), use_container_width=True)
    insight_block(notebook_content["customer.rfm"])

    section_intro(
        "Customer Segment Distribution",
        "Segment size is preserved from the notebook and can be narrowed to the selected customer groups.",
    )
    st.plotly_chart(segment_distribution(segment_counts), use_container_width=True)
    insight_block(notebook_content["customer.segment_distribution"])

    section_intro(
        "Top Customers by CLV",
        "Lifetime value ranking is reused from the notebook's CLV section and filtered to the selected segments.",
    )
    top_clv = (
        filtered_rfm.rename(columns={"Monetary": "CLV"})
        .nlargest(20, "CLV")
        .copy()
        .reset_index(drop=True)
    )
    top_clv["Customer"] = [f"Customer {i}" for i in range(1, len(top_clv) + 1)]
    st.plotly_chart(top_customers_by_clv(top_clv), use_container_width=True)
    insight_block(notebook_content["customer.top_clv"])

    col1, col2 = st.columns(2)
    with col1:
        section_intro(
            "Customer Retention Curve",
            "Average retention by month since first purchase, carried over from the notebook's cohort analysis.",
        )
        st.plotly_chart(
            retention_curve_chart(datasets["retention_curve"]),
            use_container_width=True,
        )
        insight_block(notebook_content["customer.retention_curve"])

    with col2:
        section_intro(
            "Cohort Heatmap",
            "The notebook's retention matrix is preserved to show repeat purchasing across cohorts.",
        )
        st.plotly_chart(retention_heatmap(datasets["retention"]), use_container_width=True)
        insight_block(notebook_content["customer.cohort_heatmap"])
