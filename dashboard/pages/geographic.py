import streamlit as st

from utils.figures import brazil_revenue_choropleth, delivery_time_by_state, revenue_by_state_bar
from utils.ui import insight_block, page_header, section_intro


def render(datasets, notebook_content, geojson):
    page_header(
        "Geographic Analytics",
        "Regional revenue concentration and delivery performance across Brazilian states using the exported notebook aggregates.",
    )

    st.sidebar.markdown("### Geographic Filters")
    state_options = sorted(datasets["state_revenue"]["customer_state"].dropna().unique().tolist())
    selected_states = st.sidebar.multiselect(
        "States",
        options=state_options,
        default=state_options,
        key="geo_states",
    )

    if not selected_states:
        st.info("Select at least one state to display the geographic analytics views.")
        return

    state_revenue = datasets["state_revenue"][
        datasets["state_revenue"]["customer_state"].isin(selected_states)
    ].copy()
    delivery_state = datasets["delivery_state"][
        datasets["delivery_state"]["customer_state"].isin(selected_states)
    ].copy()

    section_intro(
        "Revenue by State",
        "The choropleth preserves the notebook's map logic while reading the GeoJSON from a local asset.",
    )
    st.plotly_chart(
        brazil_revenue_choropleth(state_revenue, geojson),
        use_container_width=True,
    )
    insight_block(notebook_content["geographic.choropleth"])

    section_intro(
        "Average Delivery Time by State",
        "State-level delivery performance is reused directly from the delivery analytics notebook section.",
    )
    st.plotly_chart(delivery_time_by_state(delivery_state), use_container_width=True)
    insight_block(notebook_content["delivery.review_relationship"])

    section_intro(
        "Top Performing States",
        "The bar ranking highlights the leading commercial states in the current filtered view.",
    )
    top_states = state_revenue.nlargest(min(10, len(state_revenue)), "Revenue")
    st.plotly_chart(revenue_by_state_bar(top_states), use_container_width=True)
    insight_block(notebook_content["revenue.revenue_by_state"])
