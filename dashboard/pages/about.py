import streamlit as st

from utils.ui import page_header


def render(notebook_content):
    page_header(
        "About",
        "Project context, dataset scope, recommendations, and future direction sourced from the notebook's executive summary.",
    )

    st.subheader("Project Summary")
    st.markdown(notebook_content["about.key_findings"])

    st.subheader("Dataset Description")
    st.markdown(
        """
        The analysis is built on the Brazilian Olist e-commerce datasets included locally under `dashboard/data/`.
        The notebook integrates customers, orders, order items, payments, reviews, products, and category translations
        into a single analytical workflow focused on revenue, customers, products, logistics, and payment behavior.
        """
    )

    st.subheader("Technology Stack")
    st.markdown(
        """
        - Python
        - Streamlit
        - Pandas
        - NumPy
        - Plotly Express
        - Plotly Graph Objects
        - SciPy
        """
    )

    st.subheader("Business Recommendations")
    st.markdown(notebook_content["about.recommendations"])

    st.subheader("Project Limitations")
    st.markdown(notebook_content["about.limitations"])

    st.subheader("Future Improvements")
    st.markdown(notebook_content["about.future_work"])

    st.subheader("GitHub Repository")
    st.markdown("[GitHub Repository Link](https://github.com/anuragx02/Exploratory-Data-Analysis)")

