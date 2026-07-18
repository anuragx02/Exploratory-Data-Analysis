import streamlit as st


def apply_app_style():
    st.set_page_config(
        page_title="Brazilian E-Commerce Analytics Dashboard",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(
        """
        <style>
        header[data-testid="stHeader"] {
            background: rgba(247, 248, 250, 0.92);
            border-bottom: 1px solid #e5e7eb;
        }
        .stApp {
            background: #f7f8fa;
            color: #0f172a;
        }
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
            max-width: 1440px;
        }
        [data-testid="stSidebar"] {
            background: #ffffff;
            border-right: 1px solid #e5e7eb;
        }
        [data-testid="stSidebarNav"] {
            display: none;
        }
        [data-testid="stSidebar"] .stRadio > div {
            gap: 0.25rem;
        }
        [data-testid="stSidebar"] .stRadio label {
            border-radius: 12px;
            padding: 0.2rem 0.35rem;
            transition: background-color 0.15s ease;
        }
        [data-testid="stSidebar"] .stRadio label:hover {
            background: #f8fafc;
        }
        [data-testid="stMetric"] {
            background: #ffffff;
            border: 1px solid #e5e7eb;
            border-radius: 18px;
            padding: 1rem 1.1rem;
            box-shadow: 0 12px 24px rgba(15, 23, 42, 0.04);
            min-height: 132px;
        }
        [data-testid="stMetricLabel"] {
            color: #475569;
            font-weight: 600;
        }
        [data-testid="stMetricValue"] {
            color: #0f172a;
        }
        div[data-testid="stMetricDelta"] {
            color: #2563eb;
        }
        [data-testid="stPlotlyChart"] {
            background: #ffffff;
            border: 1px solid #e5e7eb;
            border-radius: 20px;
            padding: 0.75rem 0.75rem 0.25rem 0.75rem;
            box-shadow: 0 12px 24px rgba(15, 23, 42, 0.04);
        }
        .dashboard-caption {
            color: #475569;
            font-size: 0.95rem;
            margin-bottom: 0.5rem;
        }
        .dashboard-sidebar-title {
            font-size: 1.1rem;
            font-weight: 700;
            color: #0f172a;
            margin-bottom: 0.5rem;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def page_header(title, description):
    st.title(title)
    st.markdown(f"<p class='dashboard-caption'>{description}</p>", unsafe_allow_html=True)


def section_intro(title, description):
    st.markdown(f"### {title}")
    st.markdown(f"<p class='dashboard-caption'>{description}</p>", unsafe_allow_html=True)


def insight_block(markdown_text):
    with st.expander("Business Insight", expanded=False):
        st.markdown(markdown_text)


def render_metric_card(label, value, delta=None):
    st.metric(label, value, delta=delta)
