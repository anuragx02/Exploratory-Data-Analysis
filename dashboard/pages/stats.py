import streamlit as st

from utils.ui import insight_block, page_header, section_intro


def render(datasets, notebook_content):
    page_header(
        "Statistical Analysis",
        "Notebook statistical outputs displayed as-is for business interpretation, without altering the underlying ANOVA or Chi-Square logic.",
    )

    anova = datasets["anova_results"].iloc[0]
    chi_square = datasets["chi_square_results"].iloc[0]

    col1, col2 = st.columns(2)
    with col1:
        section_intro(
            "ANOVA Results",
            "This test checks whether average delivery time differs significantly across review scores.",
        )
        st.metric("F-statistic", f"{anova['f_statistic']:.2f}")
        st.metric("P-value", f"{anova['p_value']:.6f}")
        st.info(anova["decision"])
        st.success(anova["interpretation"])
        insight_block(notebook_content["stats.anova"])

    with col2:
        section_intro(
            "Chi-Square Results",
            "This section preserves the notebook's exact Chi-Square implementation and business interpretation.",
        )
        st.metric("Chi-Square Statistic", f"{chi_square['chi_square_statistic']:.2f}")
        st.metric("P-value", f"{chi_square['p_value']:.6f}")
        st.metric("Degrees of Freedom", f"{int(chi_square['degrees_of_freedom'])}")
        st.info(chi_square["decision"])
        st.success(chi_square["interpretation"])
        insight_block(notebook_content["stats.chi_square"])

