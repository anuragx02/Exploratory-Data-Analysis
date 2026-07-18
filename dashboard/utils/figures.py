import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots


def plotly_style(fig):
    fig.update_layout(
        height=420,
        title_x=0.5,
        title_font_size=18,
        showlegend=False,
        margin=dict(l=30, r=10, t=60, b=30),
        paper_bgcolor="white",
        plot_bgcolor="white",
    )
    return fig


def build_monthly_revenue(master_df):
    monthly_revenue = (
        master_df.set_index("order_purchase_timestamp")["actual_revenue"]
        .resample("ME")
        .sum()
        .reset_index()
        .rename(
            columns={
                "order_purchase_timestamp": "month",
                "actual_revenue": "revenue",
            }
        )
    )
    return monthly_revenue.iloc[:-2]


def build_kpis(master_df):
    total_revenue = master_df["actual_revenue"].sum()
    total_orders = master_df["order_id"].nunique()
    total_customers = master_df["customer_unique_id"].nunique()
    average_order_value = total_revenue / total_orders if total_orders else 0
    return {
        "total_revenue": total_revenue,
        "total_orders": total_orders,
        "total_customers": total_customers,
        "average_order_value": average_order_value,
    }


def monthly_revenue_trend(monthly_revenue):
    fig = px.line(
        monthly_revenue,
        x="month",
        y="revenue",
        markers=True,
        title="Monthly Revenue Trend",
        labels={
            "month": "Month",
            "revenue": "Revenue (BRL)",
        },
    )
    return plotly_style(fig)


def customer_revenue_concentration(customer_revenue):
    customers_80 = (customer_revenue["cum_pct"] < 80).sum() + 1
    customer_share = round(customers_80 / len(customer_revenue) * 100, 2)

    fig = px.line(
        customer_revenue,
        x=range(len(customer_revenue)),
        y="cum_pct",
        title=(
            "Customer Revenue Concentration"
            f"<br><sup>{customers_80:,} customers ({customer_share}% of customers) generate 80% of revenue</sup>"
        ),
    )
    fig.add_hline(y=80, line_dash="dash")
    fig.update_xaxes(title="Customers Ranked by Revenue")
    fig.update_yaxes(title="Cumulative Revenue (%)")
    fig.add_vline(x=customers_80, line_dash="dash", line_color="red")
    fig.update_layout(height=500)
    return plotly_style(fig)


def pareto_analysis(pareto_df):
    categories_80 = (pareto_df["cum_pct"] < 80).sum() + 1
    pareto_plot = pareto_df[pareto_df["cum_pct"] <= 85]

    fig = make_subplots(specs=[[{"secondary_y": True}]])
    fig.add_trace(
        go.Bar(
            x=pareto_plot["product_category_name_english"],
            y=pareto_plot["price"],
            name="Revenue",
            hovertemplate="<b>%{x}</b><br>Revenue: R$%{y:,.0f}<extra></extra>",
        ),
        secondary_y=False,
    )
    fig.add_trace(
        go.Scatter(
            x=pareto_plot["product_category_name_english"],
            y=pareto_plot["cum_pct"],
            mode="lines+markers",
            name="Cumulative %",
            hovertemplate="<b>%{x}</b><br>Cumulative Revenue: %{y:.1f}%<extra></extra>",
        ),
        secondary_y=True,
    )
    fig.add_hline(y=80, line_dash="dash", line_width=2, secondary_y=True)
    fig.update_layout(
        title=(
            "Pareto Analysis of Product Revenue"
            f"<br><sup>{categories_80} categories generate 80% of total revenue</sup>"
        ),
        height=550,
    )
    fig.update_yaxes(title_text="Revenue (BRL)", secondary_y=False)
    fig.update_yaxes(
        title_text="Cumulative Revenue (%)",
        range=[0, 100],
        secondary_y=True,
    )
    fig.update_xaxes(showticklabels=False)
    return plotly_style(fig)


def brazil_revenue_choropleth(state_revenue, geojson):
    fig = px.choropleth(
        state_revenue,
        locations="customer_state",
        locationmode="geojson-id",
        geojson=geojson,
        featureidkey="properties.sigla",
        color="Revenue",
        hover_name="State",
        hover_data={
            "Revenue": ":,.0f",
            "Orders": ":,",
            "AOV": ":.2f",
        },
        color_continuous_scale="YlGnBu",
        title="Regional Revenue Distribution in Brazil",
    )
    fig.update_geos(
        fitbounds="locations",
        visible=False,
        showcountries=True,
        countrycolor="white",
        showcoastlines=False,
        showframe=False,
    )
    fig.update_layout(
        height=650,
        margin=dict(l=20, r=20, t=70, b=20),
        coloraxis_colorbar=dict(
            title="Revenue (BRL)",
            tickformat=",.0s",
            ticks="outside",
        ),
    )
    fig.update_traces(
        hovertemplate=(
            "<b>State:</b> %{hovertext}<br>"
            "<b>Revenue:</b> R$%{z:,.0f}<br>"
            "<b>Orders:</b> %{customdata[0]:,.0f}<br>"
            "<b>Average Order Value:</b> R$%{customdata[1]:.2f}<extra></extra>"
        )
    )
    return plotly_style(fig)


def rfm_segmentation(sample_rfm):
    fig = px.scatter(
        sample_rfm,
        x="Recency",
        y="Monetary",
        color="Segment",
        hover_data=["Frequency", "RFM_Score"],
        title="Customer RFM Segmentation",
        opacity=0.55,
    )
    fig.update_xaxes(title="Recency (Days Since Last Purchase)")
    fig.update_yaxes(title="Monetary Value (BRL)", type="log")
    fig.update_layout(height=600, showlegend=True)
    return plotly_style(fig)


def segment_distribution(segment_counts):
    fig = px.bar(
        segment_counts,
        x="Segment",
        y="Customers",
        text="Customers",
        color="Segment",
        title="Customer Segment Distribution",
    )
    fig.update_traces(
        textposition="outside",
        hovertemplate="<b>%{x}</b><br>Customers: %{y:,}<extra></extra>",
    )
    return plotly_style(fig)


def top_customers_by_clv(top_clv):
    fig = px.bar(
        top_clv.sort_values("CLV"),
        x="CLV",
        y="Customer",
        orientation="h",
        text="CLV",
        hover_data=["customer_unique_id"],
        title="Top 20 Customers by Lifetime Value",
    )
    fig.update_traces(
        texttemplate="R$%{text:,.0f}",
        textposition="outside",
        hovertemplate="<b>%{customdata[0]}</b><br>CLV: R$%{x:,.2f}<extra></extra>",
    )
    fig.update_xaxes(title="Customer Lifetime Value (BRL)")
    fig.update_xaxes(range=[0, top_clv["CLV"].max() * 1.1])
    return plotly_style(fig)


def retention_heatmap(retention):
    fig = px.imshow(
        retention.round(2),
        aspect="auto",
        color_continuous_scale="Blues",
        zmin=0,
        zmax=1,
        title="Customer Cohort Retention Heatmap",
    )
    fig.update_xaxes(title="Months Since First Purchase")
    fig.update_yaxes(title="Customer Cohort")
    fig.update_layout(height=500)
    return plotly_style(fig)


def retention_curve_chart(retention_curve):
    fig = px.line(
        retention_curve,
        x="Months",
        y="Retention",
        markers=True,
        title="Overall Customer Retention Curve",
        hover_data=["Cohorts"],
    )
    fig.update_traces(
        hovertemplate=(
            "<b>Month %{x}</b><br>"
            "Retention: %{y:.2f}%<br>"
            "Cohorts: %{customdata[0]}<extra></extra>"
        )
    )
    month_one = retention_curve.loc[retention_curve["Months"] == 1, "Retention"]
    if not month_one.empty:
        fig.add_annotation(
            x=1,
            y=month_one.iloc[0],
            text="<b>Largest Drop</b>",
            showarrow=True,
            arrowhead=2,
            ax=-30,
            ay=-40,
        )
    fig.update_xaxes(title="Months Since First Purchase")
    fig.update_yaxes(title="Average Retention (%)")
    return plotly_style(fig)


def revenue_by_state_bar(state_revenue):
    fig = px.bar(
        state_revenue,
        x="customer_state",
        y="Revenue",
        title="Top States by Revenue",
        labels={
            "customer_state": "State",
            "Revenue": "Revenue (BRL)",
        },
    )
    fig.update_traces(
        hovertemplate="<b>State:</b> %{x}<br><b>Revenue:</b> R$%{y:,.2f}<extra></extra>"
    )
    return plotly_style(fig)


def delivery_time_by_state(delivery_state):
    fig = px.bar(
        delivery_state,
        x="Avg_Delivery_Time",
        y="customer_state",
        orientation="h",
        text="Avg_Delivery_Time",
        color="Avg_Delivery_Time",
        color_continuous_scale="RdYlGn_r",
        title="Average Delivery Time by State",
    )
    fig.update_traces(
        texttemplate="%{text:.1f} days",
        textposition="outside",
        hovertemplate=(
            "<b>State:</b> %{y}<br>"
            "<b>Average Delivery Time:</b> %{x:.1f} days<br>"
            "<b>Orders:</b> %{customdata[0]:,}<extra></extra>"
        ),
        customdata=delivery_state[["Orders"]],
    )
    fig.update_xaxes(title="Average Delivery Time (Days)")
    fig.update_yaxes(title="State")
    fig.update_layout(height=700, coloraxis_showscale=False)
    return plotly_style(fig)


def product_category_treemap(category_summary):
    fig = px.treemap(
        category_summary,
        path=["Category"],
        values="Revenue",
        color="Avg_Review",
        color_continuous_scale="RdYlGn",
        hover_data={
            "Revenue": ":,.0f",
            "Orders": ":,",
            "Avg_Review": ":.2f",
        },
        title="Product Category Performance",
    )
    fig.update_traces(
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Revenue: R$%{value:,.0f}<br>"
            "Orders: %{customdata[1]:,.0f}<br>"
            "Average Review: %{customdata[2]:.2f}<extra></extra>"
        )
    )
    fig.update_layout(
        height=700,
        margin=dict(t=60, l=10, r=10, b=10),
        coloraxis_colorbar=dict(title="Average Review"),
    )
    return plotly_style(fig)


def top_product_categories(category_revenue):
    plot_df = category_revenue.sort_values("price", ascending=False).head(15)
    fig = px.bar(
        plot_df.sort_values("price", ascending=True),
        x="price",
        y="product_category_name_english",
        orientation="h",
        title="Top 15 Product Categories by Revenue",
        labels={
            "price": "Revenue (BRL)",
            "product_category_name_english": "Product Category",
        },
    )
    fig.update_traces(
        hovertemplate="<b>%{y}</b><br>Revenue: R$%{x:,.2f}<extra></extra>"
    )
    return plotly_style(fig)


def delivery_time_vs_review(delivery_review):
    fig = px.bar(
        delivery_review,
        x="review_score",
        y="Avg_Delivery",
        text="Avg_Delivery",
        color="Avg_Delivery",
        color_continuous_scale="RdYlGn_r",
        title="Average Delivery Time by Customer Review Score",
    )
    fig.update_traces(
        texttemplate="%{text:.1f} days",
        textposition="outside",
        hovertemplate=(
            "<b>Review Score:</b> %{x} ⭐<br>"
            "<b>Average Delivery:</b> %{y:.1f} days<br>"
            "<b>Orders:</b> %{customdata[0]:,}<extra></extra>"
        ),
        customdata=delivery_review[["Orders"]],
    )
    fig.update_xaxes(title="Customer Review Score")
    fig.update_yaxes(title="Average Delivery Time (Days)")
    fig.update_layout(height=550, coloraxis_showscale=False)
    return plotly_style(fig)


def payment_method_distribution(payment_summary):
    fig = px.pie(
        payment_summary,
        names="Payment Method",
        values="Orders",
        hole=0.5,
        title="Distribution of Payment Methods",
    )
    fig.update_traces(
        textinfo="percent+label",
        hovertemplate="<b>%{label}</b><br>Orders: %{value:,}<br>Share: %{percent}<extra></extra>",
    )
    fig.update_layout(height=600, showlegend=True)
    return plotly_style(fig)


def average_order_value_by_payment(payment_value):
    sorted_df = payment_value.sort_values("Avg_Order_Value")
    fig = px.bar(
        sorted_df,
        x="Avg_Order_Value",
        y="Payment Method",
        orientation="h",
        text="Avg_Order_Value",
        color="Avg_Order_Value",
        color_continuous_scale="Blues",
        title="Average Order Value by Payment Method",
    )
    fig.update_traces(
        texttemplate="R$%{text:,.0f}",
        marker_color="#4F46E5",
        textposition="outside",
        customdata=sorted_df[["Orders"]],
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Average Order Value: R$%{x:,.2f}<br>"
            "Orders: %{customdata[0]:,}<extra></extra>"
        ),
    )
    fig.update_layout(height=500, coloraxis_showscale=False)
    fig.update_xaxes(
        title="Average Order Value (BRL)",
        range=[0, payment_value["Avg_Order_Value"].max() * 1.12],
    )
    fig.update_yaxes(title="Payment Method")
    return plotly_style(fig)

