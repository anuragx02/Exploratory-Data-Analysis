import streamlit as st

from utils.figures import (
    brazil_revenue_choropleth,
    customer_revenue_concentration,
    monthly_revenue_trend,
    pareto_analysis,
    revenue_by_state_bar,
)
from utils.ui import insight_block, page_header, section_intro


def render(datasets, notebook_content, geojson):
    page_header(
        "Revenue Analytics",
        "Revenue trends, concentration, and regional performance presented with the notebook's original analytical logic.",
    )

    st.sidebar.markdown("### Revenue Filters")
    top_states = st.sidebar.slider(
        "Top states in ranking",
        min_value=5,
        max_value=27,
        value=15,
        key="revenue_top_states",
    )

    section_intro(
        "Monthly Revenue Trend",
        "The notebook's month-end revenue aggregation converted from `fig.show()` to Streamlit.",
    )
    st.plotly_chart(
        monthly_revenue_trend(datasets["monthly_revenue"]),
        use_container_width=True,
    )
    insight_block(notebook_content["overview.monthly_revenue"])

    section_intro(
        "Revenue Concentration",
        "Customer cumulative revenue share shows how diversified or concentrated the revenue base is.",
    )
    st.plotly_chart(
        customer_revenue_concentration(datasets["customer_revenue"]),
        use_container_width=True,
    )
    insight_block(notebook_content["revenue.customer_concentration"])

    section_intro(
        "Pareto Analysis",
        "Category-level revenue contribution is preserved from the notebook to highlight the 80/20 pattern.",
    )
    st.plotly_chart(pareto_analysis(datasets["pareto_df"]), use_container_width=True)
    insight_block(notebook_content["revenue.pareto"])

    section_intro(
        "Brazil Revenue Choropleth",
        "State-level revenue is plotted against a local Brazil GeoJSON stored in the dashboard assets directory.",
    )
    choropleth_df = datasets["state_revenue"].copy()
    st.plotly_chart(
        brazil_revenue_choropleth(choropleth_df, geojson),
        use_container_width=True,
    )
    insight_block(notebook_content["geographic.choropleth"])

    section_intro(
        f"Top {top_states} States by Revenue",
        "This ranking mirrors the notebook's state revenue view and surfaces the strongest commercial regions.",
    )
    top_states_df = datasets["state_revenue"].nlargest(top_states, "Revenue")
    st.plotly_chart(revenue_by_state_bar(top_states_df), use_container_width=True)
    insight_block(notebook_content["revenue.revenue_by_state"])
