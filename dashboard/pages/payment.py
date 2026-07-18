import streamlit as st

from utils.figures import average_order_value_by_payment, payment_method_distribution
from utils.ui import insight_block, page_header, section_intro


def render(datasets, notebook_content):
    page_header(
        "Payment Analytics",
        "Payment mix and order value by method, using the exported notebook calculations without changing the analytical behavior.",
    )

    st.sidebar.markdown("### Payment Filters")
    method_options = datasets["payment_summary"]["Payment Method"].tolist()
    selected_methods = st.sidebar.multiselect(
        "Payment methods",
        options=method_options,
        default=method_options,
        key="payment_methods",
    )

    if not selected_methods:
        st.info("Select at least one payment method to display the payment analytics views.")
        return

    payment_summary = datasets["payment_summary"][
        datasets["payment_summary"]["Payment Method"].isin(selected_methods)
    ].copy()
    payment_value = datasets["payment_value"][
        datasets["payment_value"]["Payment Method"].isin(selected_methods)
    ].copy()

    section_intro(
        "Payment Method Distribution",
        "The notebook's payment mix is preserved to show how customers prefer to complete purchases.",
    )
    st.plotly_chart(payment_method_distribution(payment_summary), use_container_width=True)
    insight_block(notebook_content["payment.distribution"])

    section_intro(
        "Average Order Value by Payment Method",
        "Average spend by payment type is shown with the notebook's original aggregation and sort order.",
    )
    st.plotly_chart(
        average_order_value_by_payment(payment_value),
        use_container_width=True,
    )
    insight_block(notebook_content["payment.aov"])
