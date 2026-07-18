import streamlit as st

from utils.figures import delivery_time_by_state, delivery_time_vs_review
from utils.ui import insight_block, page_header, section_intro


def render(datasets, notebook_content):
    page_header(
        "Delivery Analytics",
        "Logistics performance views preserved from the notebook to connect fulfillment speed with customer experience.",
    )

    st.sidebar.markdown("### Delivery Filters")
    state_options = sorted(datasets["delivery_state"]["customer_state"].dropna().unique().tolist())
    selected_states = st.sidebar.multiselect(
        "States",
        options=state_options,
        default=state_options,
        key="delivery_states",
    )

    if not selected_states:
        st.info("Select at least one state to display the delivery analytics views.")
        return

    delivery_state = datasets["delivery_state"][
        datasets["delivery_state"]["customer_state"].isin(selected_states)
    ].copy()

    section_intro(
        "Average Delivery Time by State",
        "The notebook's state delivery ranking is reused directly to show where logistics performance lags.",
    )
    st.plotly_chart(delivery_time_by_state(delivery_state), use_container_width=True)
    insight_block(notebook_content["delivery.review_relationship"])

    section_intro(
        "Delivery Time vs Review Score",
        "Average delivery duration is compared against customer ratings using the original notebook grouping.",
    )
    st.plotly_chart(
        delivery_time_vs_review(datasets["delivery_review"]),
        use_container_width=True,
    )
    insight_block(notebook_content["delivery.review_relationship"])
