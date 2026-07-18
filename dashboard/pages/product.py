import streamlit as st

from utils.figures import product_category_treemap, top_product_categories
from utils.ui import insight_block, page_header, section_intro


def render(datasets, notebook_content):
    page_header(
        "Product Analytics",
        "Category performance and revenue contribution rendered from the processed product-level notebook outputs.",
    )

    st.sidebar.markdown("### Product Filters")
    top_n = st.sidebar.slider(
        "Top categories",
        min_value=5,
        max_value=20,
        value=15,
        key="product_top_n",
    )

    category_summary = datasets["category_summary"].nlargest(top_n, "Revenue").copy()
    category_revenue = datasets["category_revenue"].head(top_n).copy()

    section_intro(
        "Product Category Treemap",
        "Revenue and average review score are presented with the notebook's treemap logic for portfolio analysis.",
    )
    st.plotly_chart(product_category_treemap(category_summary), use_container_width=True)
    insight_block(notebook_content["product.treemap"])

    section_intro(
        "Top Product Categories",
        "This ranking reuses the notebook's translated category revenue aggregation without changing the underlying analysis.",
    )
    st.plotly_chart(top_product_categories(category_revenue), use_container_width=True)
    insight_block(notebook_content["revenue.top_categories"])

