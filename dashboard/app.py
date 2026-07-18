import streamlit as st

from pages import about, customer, delivery, geographic, overview, payment, product, revenue, stats
from utils.loaders import load_brazil_geojson, load_notebook_content, load_processed_datasets
from utils.ui import apply_app_style


PAGES = {
    "Overview": overview.render,
    "Revenue Analytics": revenue.render,
    "Customer Analytics": customer.render,
    "Geographic Analytics": geographic.render,
    "Product Analytics": product.render,
    "Delivery Analytics": delivery.render,
    "Payment Analytics": payment.render,
    "Statistical Analysis": stats.render,
    "About": about.render,
}


def main():
    apply_app_style()
    st.sidebar.markdown(
        "<div class='dashboard-sidebar-title'>Navigation</div>",
        unsafe_allow_html=True,
    )
    page_name = st.sidebar.radio("Go to", list(PAGES.keys()))

    try:
        datasets = load_processed_datasets()
        notebook_content = load_notebook_content()
        geojson = load_brazil_geojson()
    except FileNotFoundError as error:
        st.error(str(error))
        st.code("python -m dashboard.utils.export_data")
        st.stop()

    if page_name == "Revenue Analytics":
        PAGES[page_name](datasets, notebook_content, geojson)
    elif page_name == "Geographic Analytics":
        PAGES[page_name](datasets, notebook_content, geojson)
    elif page_name == "About":
        PAGES[page_name](notebook_content)
    else:
        PAGES[page_name](datasets, notebook_content)


if __name__ == "__main__":
    main()
